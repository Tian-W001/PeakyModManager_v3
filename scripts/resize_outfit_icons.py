"""Create 250 x 270 WebP outfit icons from images named for their outfit IDs. Requires Pillow."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageOps

IMG_DIR = Path(__file__).resolve().parent.parent / "src/renderer/src/assets/outfit_icons"
TARGET_SIZE = (250, 270)


def run(source_dir=IMG_DIR):
    skipped = 0

    with TemporaryDirectory(dir=IMG_DIR) as temp_dir:
        staged_icons = []
        for path in sorted(source_dir.iterdir()):
            if not path.is_file() or path.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp"):
                continue

            destination = IMG_DIR / path.with_suffix(".webp").name
            staged = Path(temp_dir) / destination.name
            with Image.open(path) as img:
                if path == destination and img.format == "WEBP" and img.size == TARGET_SIZE:
                    skipped += 1
                    continue
                if staged.exists():
                    raise ValueError(f"Multiple source images for {destination.name}")

                source = ImageOps.exif_transpose(img).convert("RGBA")
                output = ImageOps.pad(source, TARGET_SIZE, Image.Resampling.LANCZOS, color=(0, 0, 0, 0))
                output.save(staged, format="WEBP", quality=92, method=6)
                staged_icons.append((staged, destination))

        for staged, destination in staged_icons:
            staged.replace(destination)
            print(f"Updated: {destination.name}")

    print(f"Done. Updated: {len(staged_icons)}, Skipped (already correct): {skipped}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, default=IMG_DIR, help="Directory of original images")
    run(parser.parse_args().source_dir.resolve())
