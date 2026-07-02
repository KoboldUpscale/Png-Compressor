import os
import tempfile
from pathlib import Path
from PIL import Image


def compress_png(input_path, output_path, reduction_percent):
    original_size = os.path.getsize(input_path)
    target_size = original_size * (1 - reduction_percent / 100)

    image = Image.open(input_path).convert("RGBA")

    best_image = image
    best_size = original_size

    color_levels = [256, 224, 192, 160, 128, 96, 64, 48, 32, 24, 16, 8]

    for colors in color_levels:
        quantized = image.quantize(colors=colors)

        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
            temp_path = tmp.name

        quantized.save(
            temp_path,
            optimize=True,
            compress_level=9
        )

        size = os.path.getsize(temp_path)

        if abs(size - target_size) < abs(best_size - target_size):
            best_size = size
            best_image = quantized.copy()

        os.remove(temp_path)

        if size <= target_size:
            break

    best_image.save(
        output_path,
        optimize=True,
        compress_level=9
    )

    reduction = (1 - best_size / original_size) * 100

    print(f"{Path(input_path).name}")
    print(f" Original: {original_size / 1024:.1f} KB")
    print(f" New: {best_size / 1024:.1f} KB")
    print(f" Reduced: {reduction:.1f}%\n")


def main():
    folder = input("Enter folder containing png files:\n").strip()

    if not os.path.isdir(folder):
        print("Folder does not exist.")
        return

    try:
        reduction = float(input("Compression percentage): "))
    except ValueError:
        print("Please enter a valid number between 0 and 100.")
        return

    output_folder = os.path.join(folder, "compressed")
    os.makedirs(output_folder, exist_ok=True)

    png_files = [
        f for f in os.listdir(folder)
        if f.lower().endswith(".png")
    ]

    if not png_files:
        print("No png files found.")
        return

    print(f"\nFound {len(png_files)} pngs.\n")

    for filename in png_files:
        input_file = os.path.join(folder, filename)
        output_file = os.path.join(output_folder, filename)

        try:
            compress_png(input_file, output_file, reduction)
        except Exception as e:
            print(f"Error processing {filename}: {e}")

    print(f"compressed images saved to:\n{output_folder}")


if __name__ == "__main__":
    main()