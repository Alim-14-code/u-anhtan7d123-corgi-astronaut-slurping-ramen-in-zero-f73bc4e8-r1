import os
import sys
import shutil
import struct

def validate_png(path: str) -> None:
    # Check magic bytes
    with open(path, 'rb') as f:
        header = f.read(8)
        if header != b"\x89PNG\r\n\x1a\n":
            sys.exit('Invalid PNG magic bytes')
        # Read IHDR chunk (first after signature)
        # Length (4 bytes) and type (4 bytes)
        ihdr_len_bytes = f.read(4)
        ihdr_type = f.read(4)
        if ihdr_type != b'IHDR':
            sys.exit('IHDR chunk not found')
        ihdr_data = f.read(13)  # IHDR data is 13 bytes
        width, height = struct.unpack('>II', ihdr_data[:8])
        if width > 1024 or height > 1024:
            sys.exit(f'Image dimensions too large: {width}x{height}')
    # Size check (<=1 MiB)
    size = os.path.getsize(path)
    if size > 1024 * 1024:
        sys.exit(f'PNG size exceeds 1MiB: {size} bytes')

def main():
    # Locate entry.png alongside this script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    src_path = os.path.join(script_dir, 'entry.png')
    if not os.path.isfile(src_path):
        sys.exit('entry.png not found')
    validate_png(src_path)
    # Determine output directory (default /output)
    out_dir = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out_dir, exist_ok=True)
    dst_path = os.path.join(out_dir, 'entry.png')
    shutil.copyfile(src_path, dst_path)
    print(f'Copied entry.png to {dst_path}')

if __name__ == '__main__':
    main()
