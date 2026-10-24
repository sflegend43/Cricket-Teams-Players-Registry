import os
import uuid
from PIL import Image

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_BASE = os.path.join(BASE_DIR, 'images', 'uploads')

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

for cfg in KIND_CONFIG.values():
    os.makedirs(cfg['folder'], exist_ok=True)

def process_and_save_image(file_storage, kind='avatar'):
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

    # Generate cryptographically random filename
    filename = f"{uuid.uuid4().hex}{out_ext}"
    dest_path = os.path.join(cfg['folder'], filename)

    if out_format == 'JPEG':
        converted.save(dest_path, format='JPEG', quality=88, optimize=True)
    else:
        converted.save(dest_path, format='PNG', optimize=True)

    return f"{cfg['web_prefix']}/{filename}"
