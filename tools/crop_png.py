"""Crop a PNG to the bounding box of its non-white pixels.

Standard library only, so it works on interpreters without Pillow.
Handles 8-bit RGB/RGBA, non-interlaced PNGs (what Chrome's --screenshot writes).

Usage:
    python tools/crop_png.py in.png out.png [padding_px] [white_tolerance]
"""

import struct
import sys
import zlib

PNG_SIG = b"\x89PNG\r\n\x1a\n"


def read_png(path):
    with open(path, "rb") as f:
        data = f.read()
    if not data.startswith(PNG_SIG):
        raise SystemExit(f"{path} is not a PNG")

    pos = len(PNG_SIG)
    idat = b""
    width = height = depth = ctype = interlace = None

    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        ctype_name = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        pos += 12 + length

        if ctype_name == b"IHDR":
            width, height, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", chunk)
        elif ctype_name == b"IDAT":
            idat += chunk
        elif ctype_name == b"IEND":
            break

    if depth != 8 or ctype not in (2, 6) or interlace != 0:
        raise SystemExit(f"unsupported PNG (depth={depth}, color={ctype}, interlace={interlace})")

    channels = 3 if ctype == 2 else 4
    raw = zlib.decompress(idat)
    stride = width * channels

    pixels = bytearray(width * height * channels)
    prev = bytearray(stride)
    src = 0

    for y in range(height):
        filt = raw[src]
        src += 1
        line = bytearray(raw[src:src + stride])
        src += stride

        if filt == 1:      # Sub
            for i in range(channels, stride):
                line[i] = (line[i] + line[i - channels]) & 0xFF
        elif filt == 2:    # Up
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif filt == 3:    # Average
            for i in range(stride):
                left = line[i - channels] if i >= channels else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif filt == 4:    # Paeth
            for i in range(stride):
                a = line[i - channels] if i >= channels else 0
                b = prev[i]
                c = prev[i - channels] if i >= channels else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF

        pixels[y * stride:(y + 1) * stride] = line
        prev = line

    return width, height, channels, pixels


def write_png(path, width, height, channels, pixels):
    ctype = 2 if channels == 3 else 6
    stride = width * channels
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]

    def chunk(tag, payload):
        return (
            struct.pack(">I", len(payload))
            + tag
            + payload
            + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)
        )

    out = PNG_SIG
    out += chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, ctype, 0, 0, 0))
    out += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    out += chunk(b"IEND", b"")

    with open(path, "wb") as f:
        f.write(out)


def main():
    src = sys.argv[1]
    dst = sys.argv[2]
    pad = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    tol = int(sys.argv[4]) if len(sys.argv) > 4 else 250

    width, height, channels, pixels = read_png(src)
    stride = width * channels

    min_x, min_y, max_x, max_y = width, height, -1, -1
    for y in range(height):
        row = y * stride
        for x in range(width):
            i = row + x * channels
            if pixels[i] < tol or pixels[i + 1] < tol or pixels[i + 2] < tol:
                if x < min_x:
                    min_x = x
                if x > max_x:
                    max_x = x
                if y < min_y:
                    min_y = y
                if y > max_y:
                    max_y = y

    if max_x < 0:
        raise SystemExit("image is blank")

    left = max(0, min_x - pad)
    top = max(0, min_y - pad)
    right = min(width, max_x + 1 + pad)
    bottom = min(height, max_y + 1 + pad)

    new_w, new_h = right - left, bottom - top
    cropped = bytearray(new_w * new_h * channels)
    for y in range(new_h):
        src_off = (top + y) * stride + left * channels
        cropped[y * new_w * channels:(y + 1) * new_w * channels] = pixels[src_off:src_off + new_w * channels]

    write_png(dst, new_w, new_h, channels, cropped)
    print(f"{src}: {width}x{height} -> {dst}: {new_w}x{new_h}")


if __name__ == "__main__":
    main()
