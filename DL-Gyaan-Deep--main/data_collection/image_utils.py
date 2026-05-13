"""
Shared image utility functions for all scrapers.
Saves every valid image as .jpg — deduplication happens at clean step only.
"""

import hashlib
from PIL import Image
from io import BytesIO

# Minimum size — kept low to maximize downloads, cleaner will handle quality
MIN_SIZE = 100


def get_image_hash(img_bytes):
    return hashlib.md5(img_bytes).hexdigest()


def save_as_jpg(img_bytes, save_path_no_ext):
    """
    Convert any image format to .jpg and save.
    Returns (final_path, hash) or (None, None) on failure.
    """
    try:
        img = Image.open(BytesIO(img_bytes))
        w, h = img.size
        if w < MIN_SIZE or h < MIN_SIZE:
            return None, None
        # Handle all PIL modes
        if img.mode in ("RGBA", "P", "LA"):
            img = img.convert("RGB")
        elif img.mode not in ("RGB", "L"):
            img = img.convert("RGB")
        final_path = save_path_no_ext + ".jpg"
        img.save(final_path, "JPEG", quality=90, optimize=True)
        return final_path, get_image_hash(img_bytes)
    except Exception:
        return None, None


def get_image_dimensions(path):
    try:
        img = Image.open(path)
        return img.size
    except Exception:
        return 0, 0
