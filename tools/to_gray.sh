#!/bin/bash

# Check if an input file is provided
if [ $# -lt 1 ]; then
    echo "Usage: $0 input_image [output_prefix]"
    echo "Example: $0 input.jpg output"
    exit 1
fi

INPUT=$1
OUTPUT_PREFIX=${2:-"output"}

# Extract filename without extension
FILENAME=$(basename -- "$INPUT")
FILENAME="${FILENAME%.*}"

# Create temporary directory for processing
TEMP_DIR=$(mktemp -d)
cleanup() {
    rm -rf "$TEMP_DIR"
}
trap cleanup EXIT

# Get image dimensions
DIMENSIONS=$(identify -format "%wx%h" "$INPUT")
WIDTH=$(echo $DIMENSIONS | cut -d'x' -f1)
HEIGHT=$(echo $DIMENSIONS | cut -d'x' -f2)
echo "Image dimensions: ${WIDTH}x${HEIGHT} pixels"

# Step 1: Convert to grayscale and apply dithering to 4 levels
convert "$INPUT" \
    -colorspace gray \
    -ordered-dither o4x4,4 \
    "$TEMP_DIR/gray_4level.png"

# Step 2: Create the two binary planes
# Plane 1 (MSB): Extract pixels with values 128 and 255
convert "$TEMP_DIR/gray_4level.png" \
    -threshold 50% \
    "$OUTPUT_PREFIX"_plane1.png

# Plane 0 (LSB): Extract pixels with values 64 and 255
convert "$TEMP_DIR/gray_4level.png" \
    \( +clone -threshold 75% \) \
    \( +clone -threshold 25% \) \
    -compose subtract -composite \
    "$OUTPUT_PREFIX"_plane0.png

# Convert PNG to raw binary format (8 pixels per byte)
convert "$OUTPUT_PREFIX"_plane0.png -depth 1 gray:${OUTPUT_PREFIX}_plane0.raw
convert "$OUTPUT_PREFIX"_plane1.png -depth 1 gray:${OUTPUT_PREFIX}_plane1.raw

echo "Generated files:"
echo "  ${OUTPUT_PREFIX}_plane0.png (LSB)"
echo "  ${OUTPUT_PREFIX}_plane1.png (MSB)"
echo "  ${OUTPUT_PREFIX}_plane0.raw (LSB binary)"
echo "  ${OUTPUT_PREFIX}_plane1.raw (MSB binary)"