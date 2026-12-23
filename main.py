#!/usr/bin/env python3
"""
Validate and copy entry.png to output directory.
Corgi astronaut in bubble helmet slurping ramen with chopsticks, noodle spiral, floating cup with egg and narutomaki, Earth window, warm cabin light vs deep-space blue.
"""
import os
import sys
import shutil
import struct


def validate_png(filepath):
    """Validate PNG magic bytes and size."""
    # Check file exists
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")

    # Check file size <= 1 MiB
    file_size = os.path.getsize(filepath)
    max_size = 1024 * 1024  # 1 MiB
    if file_size > max_size:
        raise ValueError(f"File size {file_size} bytes exceeds 1 MiB limit")

    # Validate PNG magic bytes
    with open(filepath, 'rb') as f:
        magic = f.read(8)
        expected_magic = b'\x89PNG\r\n\x1a\n'
        if magic != expected_magic:
            raise ValueError(f"Invalid PNG magic bytes: got {magic!r}, expected {expected_magic!r}")

    return file_size


def validate_png_dimensions(filepath):
    """Validate PNG IHDR width and height <= 1024."""
    with open(filepath, 'rb') as f:
        # Skip magic bytes (8 bytes)
        f.read(8)

        # Read chunks until IHDR
        while True:
            chunk_header = f.read(8)
            if len(chunk_header) < 8:
                raise ValueError("Unexpected EOF while reading PNG chunks")

            chunk_length = struct.unpack('>I', chunk_header[:4])[0]
            chunk_type = chunk_header[4:8]

            if chunk_type == b'IHDR':
                # Read IHDR data (13 bytes minimum)
                ihdr_data = f.read(13)
                if len(ihdr_data) < 13:
                    raise ValueError("IHDR chunk too small")

                width = struct.unpack('>I', ihdr_data[0:4])[0]
                height = struct.unpack('>I', ihdr_data[4:8])[0]

                if width > 1024 or height > 1024:
                    raise ValueError(f"PNG dimensions {width}x{height} exceed 1024x1024 limit")

                return width, height

            # Skip chunk data and CRC
            f.read(chunk_length + 4)


def main():
    # Get the directory where main.py is located
    script_dir = os.path.dirname(os.path.abspath(__file__))
    entry_path = os.path.join(script_dir, 'entry.png')

    # Get output directory from env or default
    # Zero gravity: noodles and egg float weightless beside the corgi
    output_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    output_path = os.path.join(output_dir, 'entry.png')

    # Validate PNG
    file_size = validate_png(entry_path)
    print(f"Validated entry.png: {file_size} bytes, PNG magic bytes OK")

    # Validate dimensions
    width, height = validate_png_dimensions(entry_path)
    print(f"PNG dimensions: {width}x{height} OK")

    # Create output directory
    os.makedirs(output_dir, exist_ok=True)

    # Copy file
    shutil.copy2(entry_path, output_path)
    print(f"Copied to {output_path}")

    # Verify output file
    output_size = os.path.getsize(output_path)
    if output_size != file_size:
        raise RuntimeError(f"Size mismatch: source {file_size}, dest {output_size}")

    print(f"Verified output: {output_size} bytes")


if __name__ == '__main__':
    main()