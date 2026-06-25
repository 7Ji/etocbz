# etocbz

Convert EhViewer gallery folders with multiple picture files into folders with
each a single CBZ containing all pictures

The CBZ (Comic-Book Zip) is just a plain zip, supported natively by EhViewer and
many common comic book readers; it saves the disk space and improves index and
IO performance, especially when you have hundreds of galleries and Android reads
those through its painfully slow sdcardfs.

FooIBar/EhViewer supports to download into CBZ since `[1.11.0] - 2024-03-09`,
but it would not convert already downloaded old galleries. This tools helps you
migrate your galleries collection into the new format.

## Usage

```sh
python3 etocbz.py INPUT_FOLDER OUTPUT_FOLDER
```

`OUTPUT_FOLDER` must not already exist. The script creates it, adds a
`.nomedia` file, and writes one output folder for each gallery found in
`INPUT_FOLDER`.

## Input layout

Gallery folders must be named with a numeric ID followed by a dash, for example:

```text
input/
  12345-Gallery title/
    00000001.jpg
    00000002.jpg
    ...
    00000996.jpg
    ...
    ComicInfo.xml
    .ehviewer
```

Only directories matching `<gallery-id>-<name>` are converted. Non-directories
and non-matching directories are skipped with warnings.

Image files are expected to have an 8-digit numeric filename stem, such as
`00000001.jpg`. If multiple files use the same numeric image ID, the largest
file is kept. Equal-size duplicates are treated as an error.

Optional files:

- `ComicInfo.xml` is copied beside the CBZ and also included inside it.
- `.ehviewer` is copied beside the CBZ.
- `thumb.*` is copied as the gallery thumbnail.
- If no `thumb.*` exists, the first image is copied as `thumb.<ext>`.

## Output layout

For each input gallery, the script creates a matching output directory:

```text
output/
  .nomedia
  12345-Gallery title/
    12345.cbz
    ComicInfo.xml
    .ehviewer
    thumb.jpg
```

The CBZ file is an uncompressed ZIP archive containing the gallery images sorted
by filename. If present, `ComicInfo.xml` is also included in the archive.

If an input gallery already contains a `.cbz` file, that gallery is copied as-is
instead of being rebuilt.

## Requirements

Python 3.9 or newer is recommended. The script only uses Python standard library
modules.
