# DNG Brightness Analysis

A Python script that scans a folder of Digital Negative (`.dng`) image
files, extracts their capture timestamps, calculates mean normalized RAW
brightness, and writes the results to a CSV file.

## What it does

For each `.dng` file in the configured image folder, the script:

1.  Retrieves image timestamps using [ExifTool](https://exiftool.org/).
2.  Reads the visible RAW sensor data with `rawpy`.
3.  Uses the camera's per-channel black levels and white level to
    normalize pixel values.
4.  Calculates the mean normalized pixel value as a percentage.
5.  Prints each successfully processed file and its results.
6.  Sorts the results by the timestamp string and exports them to a CSV
    file.

The script processes files in the target folder only; it does not
recursively scan subfolders.

## Requirements

-   Python 3
-   ExifTool installed and available on your system `PATH`
-   Python packages:
    -   `rawpy`
    -   `numpy`

The other imported modules (`os`, `csv`, `json`, and `subprocess`) are
part of Python's standard library.

## Installation

Install the Python dependencies:

``` bash
python -m pip install rawpy numpy
```

Install ExifTool using the instructions for your operating system:

https://exiftool.org/

Confirm that it is available:

``` bash
exiftool -ver
```

## Configuration

Edit the constants near the top of `main.py`:

``` python
IMAGE_FOLDER = "/home/sameer/Downloads/skylight/skylight_7-12-26_images"
OUTPUT_CSV = os.path.join(IMAGE_FOLDER, "dng_brightness_analysis.csv")
```

Set `IMAGE_FOLDER` to the directory containing your DNG files. By
default, the CSV is written to that same directory as
`dng_brightness_analysis.csv`.

Make sure the configured directory exists and that you have permission
to read its images and write the output CSV.

## Run

From a terminal, run:

``` bash
python main.py
```

The script prints the filename, capture time, and brightness for each
successfully analyzed image. At completion, it reports the number of
images processed and the CSV path.

## Brightness calculation

For each visible RAW pixel, the script subtracts the corresponding
channel's black level and divides by the available range between that
black level and the camera's white level:

``` text
normalized = clip((pixel - black_level) / (white_level - black_level), 0, 1)
brightness_percent = mean(normalized) * 100
```

The reported value is the mean of the normalized visible RAW sensor
values, expressed as a percentage and rounded to five decimal places.

This is a sensor-data brightness measure. It is not a rendered-image or
perceptual-luminance measurement: the script does not demosaic, apply a
camera profile, or convert the image to display RGB before calculating
the mean.

## Capture timestamp selection

ExifTool is asked for the following fields. The script uses the first
available value in this order:

1.  `DateTimeOriginal`
2.  `CreateDate`
3.  `DateTimeDigitized`
4.  `XMP:CreateDate`
5.  `FileModifyDate`

If none is available, the timestamp is recorded as `Not available`.

## CSV output

The output file is:

``` text
dng_brightness_analysis.csv
```

It contains these columns:

  -----------------------------------------------------------------------
  Column                              Description
  ----------------------------------- -----------------------------------
  `Filename`                          DNG image filename

  `Time Captured`                     First available timestamp from the
                                      metadata fields listed above

  `Mean RAW Brightness (%)`           Mean normalized RAW pixel value, as
                                      a percentage
  -----------------------------------------------------------------------

The CSV is written with UTF-8 with BOM encoding (`utf-8-sig`), which
helps compatibility with spreadsheet applications such as Microsoft
Excel.

Rows are sorted by the timestamp text. Entries with `Not available`
timestamps are placed at the end.

## Error handling and notes

-   If an individual DNG file cannot be read or analyzed, the script
    prints an error for that file and continues with the remaining
    files.
-   If the ExifTool command fails, timestamp extraction raises an error
    and the main analysis does not proceed.
-   Only filenames ending in `.dng` (case-insensitive) are processed.
-   The displayed image count is the number of successfully analyzed
    files included in the CSV, not necessarily the number of DNG files
    found.
-   The output CSV is overwritten each time the script runs.

## Project files

``` text
.
├── main.py
└── README.md
```

## Troubleshooting

**`exiftool` command not found**

Install ExifTool and ensure its executable is available on your system
`PATH`.

**`ModuleNotFoundError: No module named 'rawpy'` or `numpy`**

Install the missing dependency:

``` bash
python -m pip install rawpy numpy
```

**No images are processed**

Check that `IMAGE_FOLDER` points to the correct directory and that it
contains `.dng` files.

**Permission or file-read errors**

Check read permissions for the DNG files and write permissions for the
output directory.
