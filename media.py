import os
import re
import uuid
import tempfile
from PIL import Image

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IS_VERCEL = bool(os.environ.get('VERCEL'))
VOLUME_DIR = os.environ.get('RAILWAY_VOLUME_MOUNT_PATH') or os.environ.get('DATA_DIR')
if IS_VERCEL:
    RUNTIME_UPLOAD_ROOT = os.path.join(tempfile.gettempdir(), 'cricket_uploads')
elif VOLUME_DIR:
    # Hosted with a persistent disk: uploaded images must live on the disk too.
    RUNTIME_UPLOAD_ROOT = VOLUME_DIR
    os.makedirs(RUNTIME_UPLOAD_ROOT, exist_ok=True)
else:
    RUNTIME_UPLOAD_ROOT = BASE_DIR
UPLOAD_BASE = os.path.join(RUNTIME_UPLOAD_ROOT, 'images', 'uploads')
PLAYER_PIC_DIR = os.path.join(RUNTIME_UPLOAD_ROOT, 'Players Pics')

ALLOWED_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.webp'}
MAX_UPLOAD_SIZE = 3 * 1024 * 1024  # 3 MB

KIND_CONFIG = {
    'avatar': {
        'folder': os.path.join(UPLOAD_BASE, 'avatars'),
        'max_dim': (512, 512),
        'web_prefix': 'images/uploads/avatars'
    },
    'player': {
        'folder': os.path.join(UPLOAD_BASE, 'players'),
        'max_dim': (600, 800),
        'web_prefix': 'images/uploads/players'
    },
    'team': {
        'folder': os.path.join(UPLOAD_BASE, 'teams'),
        'max_dim': (512, 512),
        'web_prefix': 'images/uploads/teams'
    },
    'player_pic': {
        'folder': PLAYER_PIC_DIR,
        'max_dim': (600, 800),
        'web_prefix': 'Players Pics'
    },
    'flag': {
        'folder': os.path.join(UPLOAD_BASE, 'flags'),
        'max_dim': (400, 300),
        'web_prefix': 'images/uploads/flags'
    },
    'branding': {
        'folder': os.path.join(UPLOAD_BASE, 'branding'),
        'max_dim': (512, 512),
        'web_prefix': 'images/uploads/branding'
    }
}

def player_pic_filename(player_name, ext):
    """Builds 'Players Pics/<Player Name>.<ext>', keeping the file name the app already uses."""
    clean = re.sub(r'[<>:"/\\|?*]', '', player_name or '')
    clean = re.sub(r'\s+', ' ', clean).strip().rstrip('.')
    clean = clean[:80].strip() or 'player'
    return clean + ext

def process_and_save_image(file_storage, kind='avatar', filename_stem=None):
    """
    Validates, strips EXIF, resizes, re-encodes and saves an uploaded image.
    Returns relative web path or raises ValueError.
    """
    if kind not in KIND_CONFIG:
        raise ValueError(f"Unknown upload kind: {kind}")
        
    cfg = KIND_CONFIG[kind]
    orig_ext = os.path.splitext(file_storage.filename)[1].lower()
    if orig_ext not in ALLOWED_EXTENSIONS:
        raise ValueError("Unsupported format. Allowed: PNG, JPG, JPEG, WEBP. SVGs are not allowed.")

    # Check size
    file_storage.seek(0, os.SEEK_END)
    size = file_storage.tell()
    file_storage.seek(0)
    if size > MAX_UPLOAD_SIZE:
        raise ValueError("File exceeds maximum allowed size of 3 MB.")

    try:
        # Verify content with Pillow
        img = Image.open(file_storage)
        img.verify()
        
        # Re-open after verify
        file_storage.seek(0)
        img = Image.open(file_storage)
    except Exception as e:
        raise ValueError("Invalid or corrupted image file.") from e

    # Convert to RGB or RGBA depending on transparency
    if img.mode in ('RGBA', 'LA') or (img.mode == 'P' and 'transparency' in img.info):
        converted = img.convert('RGBA')
        out_format = 'PNG'
        out_ext = '.png'
    else:
        converted = img.convert('RGB')
        out_format = 'JPEG'
        out_ext = '.jpg'

    # Resize preserving aspect ratio within max_dim
    converted.thumbnail(cfg['max_dim'], Image.Resampling.LANCZOS)

    # Name the file after the player when a stem is given, otherwise use a random name
    if filename_stem is not None:
        filename = player_pic_filename(filename_stem, out_ext)
    else:
        filename = f"{uuid.uuid4().hex}{out_ext}"
    os.makedirs(cfg['folder'], exist_ok=True)
    dest_path = os.path.join(cfg['folder'], filename)

    if out_format == 'JPEG':
        converted.save(dest_path, format='JPEG', quality=88, optimize=True)
    else:
        converted.save(dest_path, format='PNG', optimize=True)

    return f"{cfg['web_prefix']}/{filename}"
