---
title: "ImageMagick: resizing photos from the terminal"
date: 2026-04-22T11:30:03+06:00
lastmod: 2026-04-22T11:30:03+06:00
claude: true
reviewed: true
questions:
  starter:
    - "What is a pixel, and what do an image's width and height actually measure?"
    - "What is the difference between lossy compression (JPEG) and lossless compression (PNG)?"
    - "Why does keeping the aspect ratio matter when resizing?"
    - "What is image metadata (EXIF), and what personal information can it carry?"
  intermediate:
    - "Why does shrinking an image lose detail that enlarging it can never bring back?"
    - "What does the JPEG quality setting change inside the file?"
    - "When is PNG, JPEG or WebP the better choice, and why?"
    - "Why do some phone photos appear sideways, and what is the orientation tag?"
  professional:
    - "How do resampling filters (for example Lanczos versus bilinear) affect sharpness and artefacts?"
    - "What are colour spaces and colour profiles, and what goes wrong when a profile is stripped?"
    - "Why can processing many large images run out of memory, and how do streaming libraries like libvips avoid it?"
    - "How would you design the image pipeline of a website: sizes, formats, responsive images and caching?"
showToc: true
TocOpen: false
draft: false
tags: ["linux", "images"]
---

ImageMagick resizes, converts and compresses images from the command line, one file or a whole folder at a time.

```bash
sudo apt install imagemagick
```

Version 7 uses one command, `magick`. Version 6 *(what Ubuntu and Debian ship)* uses `convert` for one file and `mogrify` for many. The options are the same; in the examples below, swap `convert` for `magick` on version 7. Check which one you have with `convert -version` or `magick -version`.

## Look first

```bash
identify photo.jpg                       # format, size, colour depth
identify -format "%wx%h\n" photo.jpg     # just width x height
ls -lh photo.jpg                         # file size
```

## Resize one photo

The aspect ratio is kept unless you say otherwise.

```bash
convert photo.jpg -resize 800x out.jpg         # 800 px wide, height follows
convert photo.jpg -resize x600 out.jpg         # 600 px tall, width follows
convert photo.jpg -resize 800x800 out.jpg      # fit inside an 800x800 box
convert photo.jpg -resize '800x800>' out.jpg   # same, but only ever shrink, never enlarge
convert photo.jpg -resize 50% out.jpg          # half the size
convert photo.jpg -resize '800x600!' out.jpg   # exactly 800x600, stretching if needed
```

Quote sizes that contain `>`, `^` or `!`, or the shell will read them as its own symbols.

## Smaller files for the web

```bash
convert photo.jpg -auto-orient -resize '1200x1200>' -quality 82 -strip out.jpg
```

- `-quality 82`: JPEG quality; 75–85 looks the same as the original to most eyes and is far smaller.
- `-strip`: removes metadata, including the GPS location phones save in photos.
- `-auto-orient`: turns the picture the right way up first. Phones often store a "rotate me" note instead of rotating the pixels, and `-strip` would delete that note.

## Change format

```bash
convert screenshot.png screenshot.jpg
convert photo.jpg -quality 80 photo.webp
```

## Square thumbnail

Fill a 300x300 square, then cut off whatever sticks out, keeping the middle:

```bash
convert photo.jpg -resize '300x300^' -gravity center -extent 300x300 thumb.jpg
```

## A whole folder at once

`mogrify` overwrites the originals unless you give it `-path`, so always send the results to another folder:

```bash
mkdir -p small
mogrify -path small -auto-orient -resize '1200x1200>' -quality 82 -strip *.jpg
```

Compare before and after:

```bash
du -sh . small
```

## A faster option for huge batches

`vipsthumbnail` *(from `libvips-tools`)* is much faster and uses less memory on big folders:

```bash
sudo apt install libvips-tools
vipsthumbnail *.jpg --size 1200 -o 'small_%s.jpg[Q=82]'
```

This writes `small_photo.jpg` next to each `photo.jpg`, at most 1200 px on the longest side.
