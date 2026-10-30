from PIL import Image
import os

art_dir = r'C:\Users\E-TIME\.gemini\antigravity\brain\84bc2c3c-00ef-458b-8619-f403108c12cb'
for img_name in ['opt_a_inside_90.png', 'opt_b_separate_90.png', 'opt_b_top15_90.png']:
    p = os.path.join(art_dir, img_name)
    if os.path.exists(p):
        im = Image.open(p)
        print(img_name, im.size)
