"""Optional spreadsheet input and portable HTML output."""
import csv
from html import escape
from pathlib import Path


def read_shots(path):
    """Read inclusive shot ranges and pipe-separated asset IDs."""
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream, strict=True)
        if rows.fieldnames != ["id", "start", "end", "assets"]:
            raise ValueError("expected CSV header id,start,end,assets")
        shots = []
        for row in rows:
            if None in row or None in row.values():
                raise ValueError(f"CSV line {rows.line_num}: expected four fields")
            try:
                start, end = int(row["start"]), int(row["end"])
            except ValueError as exc:
                raise ValueError(f"CSV line {rows.line_num}: expected whole frame numbers") from exc
            shots.append({"id": row["id"].strip(), "start": start, "end": end,
                          "assets": [key.strip() for key in row["assets"].split("|")]})
        return shots


def write_html(path, report):
    errors = report["errors"]
    if errors:
        heading = f"{len(errors)} findings"
        color = "#a53115"
        details = "<ol>" + "".join(f"<li>{escape(e)}</li>" for e in errors) + "</ol>"
    else:
        heading = "Ready for handoff"
        color = "#00684e"
        details = f"<p>Duration {report['seconds']:.3f} seconds</p>"
    page = f"""<!doctype html>
<html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>FrameManifest | {heading}</title>
<style>
body{{background:#f5f6fa;color:#142440;font:18px/1.55 system-ui;margin:8vh auto;
max-width:48rem;padding:0 1rem;overflow-wrap:anywhere}}
header{{letter-spacing:.15em;font-size:.8rem;font-weight:700}}
h1{{color:{color};line-height:1.15}}
li,p{{background:white;margin:8px 0;padding:1rem;border-left:4px solid {color}}}
</style>
<header>FRAMEMANIFEST / EXPORT CHECK</header>
<h1>{heading}</h1>{details}</html>"""
    with Path(path).open("x", encoding="utf-8") as out:
        out.write(page)
