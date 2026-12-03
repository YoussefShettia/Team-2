"""Render an .xlsx worksheet to a pixel-accurate HTML page, then screenshot it.

Usage:
    python tools/sheet_to_png.py Product_Backlog_Team2.xlsx [sheet-name] [out.html]
"""

import sys
from html import escape

from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

DEFAULT_COL_PX = 96
ROW_PX_SCALE = 1.333  # points -> pixels at 96 dpi
PAD = 24


def fill_rgb(fill):
    """Return a usable #rrggbb for a cell fill, or None when it is theme/none."""
    try:
        rgb = fill.fgColor.rgb
    except AttributeError:
        return None
    if not isinstance(rgb, str) or rgb in ("00000000", "FFFFFFFF"):
        return None
    if len(rgb) == 8:
        rgb = rgb[2:]
    return "#" + rgb


def lum(hex_color):
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255


def main():
    path = sys.argv[1]
    wb = load_workbook(path, data_only=True)
    ws = wb[sys.argv[2]] if len(sys.argv) > 2 else wb.worksheets[0]
    out = sys.argv[3] if len(sys.argv) > 3 else "sheet.html"

    max_row, max_col = ws.max_row, ws.max_column

    widths = {}
    for idx in range(1, max_col + 1):
        dim = ws.column_dimensions.get(get_column_letter(idx))
        widths[idx] = int((dim.width if dim and dim.width else 8.43) * 7.5) or DEFAULT_COL_PX
    total_w = sum(widths.values())

    merged = {}
    skipped = set()
    for rng in ws.merged_cells.ranges:
        r0, c0 = rng.min_row, rng.min_col
        merged[(r0, c0)] = (rng.max_row - r0 + 1, rng.max_col - c0 + 1)
        for r in range(rng.min_row, rng.max_row + 1):
            for c in range(rng.min_col, rng.max_col + 1):
                if (r, c) != (r0, c0):
                    skipped.add((r, c))

    rows = []

    for r in range(1, max_row + 1):
        cells = []
        for c in range(1, max_col + 1):
            if (r, c) in skipped:
                continue

            cell = ws.cell(row=r, column=c)
            value = "" if cell.value is None else str(cell.value)
            rowspan, colspan = merged.get((r, c), (1, 1))

            bg = fill_rgb(cell.fill)
            style = []
            if bg:
                style.append(f"background:{bg}")
            style.append("color:" + ("#ffffff" if bg and lum(bg) < 0.55 else "#1f2937"))
            if cell.font and cell.font.bold:
                style.append("font-weight:700")
            fs = max(10.0, (cell.font.sz if cell.font and cell.font.sz else 10) * 1.28)
            style.append(f"font-size:{fs:.1f}px")
            if cell.alignment:
                if cell.alignment.horizontal:
                    style.append(f"text-align:{cell.alignment.horizontal}")
                if cell.alignment.vertical:
                    v = {"center": "middle"}.get(cell.alignment.vertical, cell.alignment.vertical)
                    style.append(f"vertical-align:{v}")

            cells.append(
                {
                    "col": c,
                    "cols": colspan,
                    "rows": rowspan,
                    "w": sum(widths[cc] for cc in range(c, c + colspan)),
                    "text": value,
                    "fs": fs,
                    "style": style,
                }
            )

        # drop empty trailing cells so the title rows do not add dead width
        while len(cells) > 1 and not cells[-1]["text"] and not any(
            s.startswith("background") for s in cells[-1]["style"]
        ):
            cells.pop()

        rows.append({"cells": cells, "r": r})

    # a banner merged only part-way across looks unfinished on a slide, so let any
    # row that stops short of the last column stretch its final cell across
    for row in rows:
        last = row["cells"][-1]
        if last["col"] + last["cols"] - 1 < max_col and last["rows"] == 1:
            last["cols"] = max_col - last["col"] + 1

    rows_html = []
    total_h = 0
    for row in rows:
        lines = 1
        for cell in row["cells"]:
            avail = max(24, cell["w"] - 14)
            approx = 0.53 * cell["fs"] * max(1, len(cell["text"]))
            lines = max(lines, int(-(-approx // avail)))

        dim = ws.row_dimensions.get(row["r"])
        base_h = int((dim.height if dim and dim.height else 18) * ROW_PX_SCALE)
        height = max(base_h, int(lines * 16 + 9))
        total_h += height

        cells_html = []
        for cell in row["cells"]:
            attrs = ""
            if cell["rows"] > 1:
                attrs += f' rowspan="{cell["rows"]}"'
            if cell["cols"] > 1:
                attrs += f' colspan="{cell["cols"]}"'
            text = escape(cell["text"]).replace("\n", "<br>")
            cells_html.append(f'<td{attrs} style="{";".join(cell["style"])}">{text}</td>')

        rows_html.append(f'<tr style="height:{height}px">{"".join(cells_html)}</tr>')

    colgroup = "".join(f'<col style="width:{widths[i]}px">' for i in range(1, max_col + 1))

    page_w = total_w + 2 * PAD
    page_h = total_h + 2 * PAD

    html = f"""<!doctype html>
<html><head><meta charset="utf-8"><style>
    * {{ box-sizing: border-box; }}
    html, body {{ margin:0; padding:0; background:#ffffff; }}
    body {{ width:{page_w}px; height:{page_h}px; padding:{PAD}px;
            font-family: "Segoe UI", Calibri, system-ui, sans-serif; }}
    table {{ border-collapse: collapse; table-layout: fixed; width:{total_w}px;
             font-size:13px; }}
    td {{ border:1px solid #d0d7de; padding:4px 6px; white-space:normal;
          overflow:hidden; line-height:1.3; }}
</style></head><body><table>
<colgroup>{colgroup}</colgroup>
{chr(10).join(rows_html)}
</table></body></html>
"""

    with open(out, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"wrote {out}")
    print(f"page {page_w}x{page_h}")


if __name__ == "__main__":
    main()
