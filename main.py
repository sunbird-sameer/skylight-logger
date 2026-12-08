
import os
import csv
import json
import subprocess
import rawpy
import numpy as np

IMAGE_FOLDER = "/home/sameer/Downloads/skylight/skylight_7-12-26_images"
OUTPUT_CSV = os.path.join(IMAGE_FOLDER, "dng_brightness_analysis.csv")


def get_capture_times():
    """Extract DNG timestamps using ExifTool."""

    result = subprocess.run(
        [
            "exiftool",
            "-json",
            "-DateTimeOriginal",
            "-CreateDate",
            "-DateTimeDigitized",
            "-XMP:CreateDate",
            "-FileModifyDate",
            "-ext", "dng",
            IMAGE_FOLDER
        ],
        capture_output=True,
        text=True,
        check=True
    )

    metadata = json.loads(result.stdout)

    timestamps = {}

    for item in metadata:
        filename = os.path.basename(item["SourceFile"])

        timestamp = (
            item.get("DateTimeOriginal")
            or item.get("CreateDate")
            or item.get("DateTimeDigitized")
            or item.get("XMP:CreateDate")
            or item.get("FileModifyDate")
            or "Not available"
        )

        timestamps[filename] = timestamp

    return timestamps


def analyze_dng(filepath):

    with rawpy.imread(filepath) as raw:

        pixels = raw.raw_image_visible.astype(np.float32)

        black_levels = np.array(
            raw.black_level_per_channel,
            dtype=np.float32
        )

        color_map = raw.raw_colors_visible
        black_map = black_levels[color_map]

        white_level = float(raw.white_level)

        signal = pixels - black_map
        signal_range = white_level - black_map

        normalized = np.clip(
            signal / signal_range,
            0,
            1
        )

        brightness = np.mean(normalized) * 100

        return round(float(brightness), 5)


def main():

    timestamps = get_capture_times()
    results = []

    for filename in sorted(os.listdir(IMAGE_FOLDER)):

        if filename.lower().endswith(".dng"):

            filepath = os.path.join(IMAGE_FOLDER, filename)

            try:
                capture_time = timestamps.get(
                    filename, "Not available"
                )

                brightness = analyze_dng(filepath)

                results.append([
                    filename,
                    capture_time,
                    brightness
                ])

                print(
                    filename,
                    capture_time,
                    brightness
                )

            except Exception as e:
                print(f"Error processing {filename}: {e}")

    results.sort(
        key=lambda x: x[1]
        if x[1] != "Not available" else "9999"
    )

    with open(
        OUTPUT_CSV,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as f:

        writer = csv.writer(f)

        writer.writerow([
            "Filename",
            "Time Captured",
            "Mean RAW Brightness (%)"
        ])

        writer.writerows(results)

    print("\nAnalysis complete!")
    print("Images processed:", len(results))
    print("CSV:", OUTPUT_CSV)


if __name__ == "__main__":
    main()

