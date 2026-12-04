#!/usr/bin/env python3
"""Render a Temu Bulanan announcement graphic (1080x1080 PNG) with headless Chrome.

Example:
    scripts/make_event_graphic.py --date "8 Jan 2027" --special "Segera diumumkan" \
        static/img/events/temu-bulanan-2027-01.png
"""
import argparse
import html
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

parser = argparse.ArgumentParser()
parser.add_argument("output")
parser.add_argument("--date", required=True, help='e.g. "8 Jan 2027"')
parser.add_argument("--day", default="JUMAT")
parser.add_argument("--time", default="16:30–17:00 WIB")
parser.add_argument("--location", default="Online via Google Meet")
parser.add_argument("--special", action="append", required=True, help="repeat for each item")
parser.add_argument("--routine", action="append", help="repeat for each item")
args = parser.parse_args()


def items(values):
    return "".join(f"<li>{html.escape(v)}</li>" for v in values)


page = (ROOT / "scripts/event-graphic.html").read_text()
for key, value in {
    "logo": (ROOT / "static/img/qgis-logo.png").as_uri(),
    "day": html.escape(args.day),
    "date": html.escape(args.date),
    "time": html.escape(args.time),
    "location": html.escape(args.location),
    "special": items(args.special),
    "routine": items(args.routine or ["Update seputar QGIS", "Silaturahmi"]),
}.items():
    page = page.replace("{{" + key + "}}", value)

chrome = next(filter(None, map(shutil.which, ["google-chrome", "chromium", "chromium-browser"])))
with tempfile.TemporaryDirectory() as tmp:
    src = Path(tmp, "graphic.html")
    src.write_text(page)
    subprocess.run(
        [chrome, "--headless=new", "--hide-scrollbars", "--window-size=1080,1080",
         f"--screenshot={Path(args.output).resolve()}", src.as_uri()],
        check=True, capture_output=True,
    )
print(args.output)
