"""Render localized screenshots through the approved Photoshop device layout.

Requires Pillow, numpy and psd-tools. The editable PSD stays outside the website.
Usage: python build-beautiful-artwork.py TEMPLATE.psd SCREENSHOT_ROOT EXPORT_DIR
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from psd_tools import PSDImage

ROOT = Path(__file__).resolve().parents[1]
LOCALES = {'en': 'English US', 'fr': 'French', 'de': 'German',
           'es': 'Spanish Spain', 'it': 'Italian', 'pl': 'Polish', 'ja': 'Japanese'}


def main():
    template, screenshots, exports = map(Path, sys.argv[1:])
    exports.mkdir(parents=True, exist_ok=True)
    psd = PSDImage.open(template)
    assert psd.size == (2130, 1533)
    tablet, phone = psd[6], psd[15]
    assert tablet.bbox == (67, 67, 1947, 1477)
    assert phone.bbox == (1582, 371, 2104, 1485) and phone.has_mask()
    # Keep Photoshop's transformed alpha, rounded mask, frame overlays,
    # camera island, adjustment layers and stacking order unchanged.
    originals = {id(layer): layer.numpy for layer in (tablet, phone)}
    for code, language in LOCALES.items():
        for layer, device in [(tablet, 'iPad'), (phone, 'iPhone')]:
            source = screenshots / f'{language} {device}' / '01-Caribbean-Clouds-Podcast.png'
            with Image.open(source) as image:
                expected = (2752, 2064) if device == 'iPad' else (1320, 2868)
                assert image.size == expected, source
                resized = image.convert('RGB').resize(layer.size, Image.Resampling.BICUBIC)
                color = np.asarray(resized, dtype=np.float32) / 255
            original = originals[id(layer)]
            def pixels(channel=None, real_mask=True, color=color, original=original):
                if channel == 'color':
                    return color
                return original(channel, real_mask=real_mask)
            layer.numpy = pixels
        # Use the exact approved Photoshop preview for English. Other languages
        # go through the same PSD compositor with only the screen colors changed.
        image = psd.topil() if code == 'en' else psd.composite(ignore_preview=True)
        image.save(exports / f'beautiful-devices-{code}.png', optimize=True)
        destination = ROOT / 'assets' / code
        destination.mkdir(exist_ok=True)
        for width, suffix in [(1400, ''), (700, '-small')]:
            height = round(image.height * width / image.width)
            image.resize((width, height), Image.Resampling.LANCZOS).save(
                destination / f'beautiful-devices{suffix}.png', optimize=True)
        print(f'{code}: exported full-size and responsive device images', flush=True)


if __name__ == '__main__':
    main()
