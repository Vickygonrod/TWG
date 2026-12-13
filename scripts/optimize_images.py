from pathlib import Path
from PIL import Image, ImageOps

FOLDERS = [
    Path("src/front/images"),
    Path("public")
]

EXTENSIONS = {".png", ".jpg", ".jpeg"}

total_before = 0
total_after = 0

for folder in FOLDERS:

    if not folder.exists():
        continue

    for file in folder.rglob("*"):

        if file.suffix.lower() not in EXTENSIONS:
            continue

        output = file.with_suffix(".webp")

        if output.exists():
            continue

        try:
            with Image.open(file) as original:

                if getattr(original, "is_animated", False):
                    continue

                image = ImageOps.exif_transpose(original)

                is_logo = "logo" in file.stem.lower()

                max_size = (600, 600) if is_logo else (1600, 1600)
                quality = 90 if is_logo else 82

                image.thumbnail(
                    max_size,
                    Image.Resampling.LANCZOS
                )

                if (
                    "A" in image.getbands()
                    or "transparency" in image.info
                ):
                    image = image.convert("RGBA")
                else:
                    image = image.convert("RGB")

                image.save(
                    output,
                    "WEBP",
                    quality=quality,
                    method=6
                )

            before = file.stat().st_size
            after = output.stat().st_size

            if after >= before:
                output.unlink()
                print(f"SKIPPED: {file.name}")
                continue

            total_before += before
            total_after += after

            reduction = (1 - after / before) * 100

            print(
                f"{file.name} -> {output.name} | "
                f"{before / 1024:.1f} KB -> "
                f"{after / 1024:.1f} KB | "
                f"-{reduction:.1f}%"
            )

        except Exception as error:
            print(f"ERROR: {file.name}: {error}")

print("\n--- SUMMARY ---")
print(f"Before: {total_before / 1024 / 1024:.2f} MB")
print(f"After: {total_after / 1024 / 1024:.2f} MB")

if total_before:
    print(
        f"Reduction: "
        f"{(1 - total_after / total_before) * 100:.1f}%"
    )
