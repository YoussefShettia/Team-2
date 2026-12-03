"""Extract embedded images from a PDF with stdlib only.

Usage: pdf_extract_images.py input.pdf outdir
Handles /DCTDecode (JPEG passthrough) and 8-bit /FlateDecode RGB or Gray
images (re-encoded as PNG). Other filters are reported and skipped.
"""
import os
import re
import struct
import sys
import zlib


def png(width, height, color_type, rows_bytes):
    """color_type 2 = RGB, 0 = gray. rows_bytes already has no filter bytes."""
    bpp = 3 if color_type == 2 else 1

    def chunk(tag, payload):
        return (
            struct.pack(">I", len(payload))
            + tag
            + payload
            + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)
        )

    raw = bytearray()
    stride = width * bpp
    for y in range(height):
        raw.append(0)
        raw += rows_bytes[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", width, height, 8, color_type, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + chunk(b"IEND", b"")
    )


def num(dictionary, key, default=None):
    m = re.search(rb"/" + key + rb"\s+(\d+)", dictionary)
    return int(m.group(1)) if m else default


def main():
    pdf_path, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    data = open(pdf_path, "rb").read()

    found = 0
    for m in re.finditer(rb"(\d+)\s+(\d+)\s+obj", data):
        obj_num = int(m.group(1))
        start = m.end()
        endobj = data.find(b"endobj", start)
        if endobj < 0:
            continue
        body = data[start:endobj]
        if b"/Image" not in body:
            continue

        sm = re.search(rb"stream\r?\n", body)
        if not sm:
            continue
        dictionary = body[: sm.start()]
        stream = body[sm.end():]
        e = stream.rfind(b"endstream")
        if e >= 0:
            stream = stream[:e]
        stream = stream.rstrip(b"\r\n")

        width = num(dictionary, b"Width")
        height = num(dictionary, b"Height")
        bits = num(dictionary, b"BitsPerComponent", 8)
        filters = b" ".join(re.findall(rb"/(\w*Decode)", dictionary))
        print(f"obj {obj_num}: {width}x{height} {bits}bpc filters={filters.decode()} "
              f"bytes={len(stream)} cs={re.findall(rb'/ColorSpace\\s*/?(\\w+)', dictionary)}")

        if b"/DCTDecode" in dictionary:
            out = os.path.join(outdir, f"obj{obj_num}.jpg")
            open(out, "wb").write(stream)
            found += 1
            continue

        if b"/FlateDecode" not in dictionary or bits != 8:
            print(f"  -> skipped (unsupported)")
            continue

        try:
            pix = zlib.decompress(stream)
        except Exception as exc:  # noqa: BLE001
            print(f"  -> inflate failed: {exc}")
            continue

        if width and height and b"/DeviceRGB" in dictionary:
            ct = 2
        elif width and height and (b"/DeviceGray" in dictionary or b"/DeviceGRAY" in dictionary):
            ct = 0
        else:
            # ICCBased colour spaces: look up the referenced profile's /N
            ref = re.search(rb"/ICCBased\s+(\d+)\s+0\s+R", dictionary)
            components = None
            if ref:
                prof = re.search(rb"(?<![0-9])" + ref.group(1) + rb"\s+0\s+obj", data)
                if prof:
                    n = num(data[prof.end():prof.end() + 400], b"N")
                    components = n
            if components == 3:
                ct = 2
            elif components == 1:
                ct = 0
            else:
                print("  -> skipped (unknown colour space)")
                continue

        if len(pix) < width * height * (3 if ct == 2 else 1):
            print("  -> skipped (short pixel buffer)")
            continue

        out = os.path.join(outdir, f"obj{obj_num}.png")
        open(out, "wb").write(png(width, height, ct, pix))
        found += 1

    print(f"extracted {found} image(s) into {outdir}")


if __name__ == "__main__":
    main()
