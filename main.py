#!/usr/bin/env python3
"""
main.py - Copy and validate entry.png for make.fun submission
Validates PNG magic bytes, file size <= 1MiB, and IHDR dimensions <= 1024x1024
"""

import os
import sys
import struct
import shutil
from pathlib import Path


PNG_MAGIC = b'\x89PNG\r\n\x1a\n'
MAX_SIZE = 1024 * 1024  # 1 MiB
MAX_DIM = 1024


def validate_png(filepath: Path) -> tuple[int, int]:
    """Validate PNG file and return (width, height). Raises ValueError on failure."""
    with open(filepath, 'rb') as f:
        # Check magic bytes
        magic = f.read(8)
        if magic != PNG_MAGIC:
            raise ValueError(f"Invalid PNG magic bytes: {magic!r}")
        
        # Read chunks until IHDR
        while True:
            chunk_header = f.read(8)
            if len(chunk_header) < 8:
                raise ValueError("Truncated PNG: incomplete chunk header")
            
            length, chunk_type = struct.unpack('>I4s', chunk_header)
            
            if chunk_type == b'IHDR':
                # IHDR chunk data: width (4), height (4), bit_depth (1), color_type (1), 
                # compression (1), filter (1), interlace (1)
                ihdr_data = f.read(13)
                if len(ihdr_data) < 13:
                    raise ValueError("Truncated PNG: incomplete IHDR")
                
                width, height = struct.unpack('>II', ihdr_data[:8])
                
                if width > MAX_DIM or height > MAX_DIM:
                    raise ValueError(f"PNG dimensions {width}x{height} exceed {MAX_DIM}x{MAX_DIM}")
                
                # Skip CRC
                f.read(4)
                return width, height
            
            elif chunk_type == b'IEND':
                raise ValueError("PNG missing IHDR chunk")
            
            else:
                # Skip chunk data + CRC
                f.read(length + 4)


def main():
    # Locate entry.png beside main.py
    script_dir = Path(__file__).parent.resolve()
    entry_png = script_dir / 'entry.png'
    
    if not entry_png.exists():
        print(f"ERROR: entry.png not found at {entry_png}", file=sys.stderr)
        sys.exit(1)
    
    # Validate file size
    file_size = entry_png.stat().st_size
    if file_size > MAX_SIZE:
        print(f"ERROR: entry.png size {file_size} bytes exceeds {MAX_SIZE} bytes (1 MiB)", file=sys.stderr)
        sys.exit(1)
    
    # Validate PNG structure and dimensions
    try:
        width, height = validate_png(entry_png)
    except ValueError as e:
        print(f"ERROR: PNG validation failed: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Determine output directory
    output_dir = Path(os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Copy to output
    output_path = output_dir / 'entry.png'
    shutil.copy2(entry_png, output_path)
    
    # Verify output
    output_size = output_path.stat().st_size
    if output_size != file_size:
        print(f"ERROR: Output size mismatch: {output_size} != {file_size}", file=sys.stderr)
        sys.exit(1)
    
    print(f"OK: Copied entry.png ({width}x{height}, {file_size} bytes) -> {output_path}")


if __name__ == '__main__':
    main()