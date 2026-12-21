#!/bin/bash
# Renders single pages of the thesis PDF to PNG for visual checks: thesis/preview_pages.sh 3 18 25
cd "$(dirname "$0")/output" || exit 1
mkdir -p preview
"/c/Program Files/LibreOffice/program/python.exe" ../make_pdf.py "$(pwd -W 2>/dev/null || pwd)" "$@" | head -3
for p in "$@"; do
  timeout 120 "/c/Program Files/LibreOffice/program/soffice.exe" --headless --convert-to "png:draw_png_Export:{\"PixelWidth\":{\"type\":\"long\",\"value\":\"1000\"},\"PixelHeight\":{\"type\":\"long\",\"value\":\"1414\"}}" --outdir preview "preview/p$p.pdf" >/dev/null 2>&1
done
ls preview
