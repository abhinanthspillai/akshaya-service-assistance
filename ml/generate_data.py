"""Generate DUMMY documents for training the SAHAYA document classifier.

Usage:  python generate_data.py --per-type 5
Output: data/<type>/*.jpg and data/labels.csv
"""
import argparse
import csv
import io
import random
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter
from playwright.sync_api import sync_playwright

FIRST = ["Anu", "Rahul", "Meera", "Arjun", "Fathima", "Joseph", "Lakshmi", "Nikhil", "Sneha", "Ameen"]
LAST = ["Joseph", "Nair", "Menon", "Thomas", "Rahman", "Pillai", "Varghese", "Kurian", "Das", "Babu"]
PLACES = [("കോട്ടയം", "Kottayam"), ("എറണാകുളം", "Ernakulam"), ("തൃശ്ശൂർ", "Thrissur"),
          ("കൊല്ലം", "Kollam"), ("ഇടുക്കി", "Idukki"), ("പാലക്കാട്", "Palakkad")]


def number(digits):
    return "".join(random.choice("0123456789") for _ in range(digits))


def date(first_year, last_year):
    return f"{random.randint(1, 28):02d}/{random.randint(1, 12):02d}/{random.randint(first_year, last_year)}"


def person():
    return f"{random.choice(FIRST)} {random.choice(LAST)}"


def make_fields(doc_type, name, dob):
    """Return (possible titles, list of (label, value)) for one document."""
    ml, en = random.choice(PLACES)
    place = f"{ml} / {en}"
    if doc_type == "ration_card":
        return (["റേഷൻ കാർഡ് / Ration Card", "Ration Card", "പൊതുവിതരണ വകുപ്പ് / Civil Supplies"], [
            ("കാർഡ് ഉടമ / Card Holder", name),
            ("കാർഡ് നമ്പർ / Card No", number(10)),
            ("അംഗങ്ങൾ / Members", str(random.randint(1, 7))),
            ("താലൂക്ക് / Taluk", place),
            ("റേഷൻ കട / Ration Shop", number(3)),
        ])
    if doc_type == "birth_certificate":
        return (["ജനന സർട്ടിഫിക്കറ്റ് / Birth Certificate", "Birth Certificate", "ജനന രജിസ്ട്രേഷൻ / Birth Registration"], [
            ("പേര് / Name", name),
            ("ജനന തീയതി / Date of Birth", dob),
            ("പിതാവ് / Father", person()),
            ("മാതാവ് / Mother", person()),
            ("ജനന സ്ഥലം / Place of Birth", place),
            ("രജിസ്ട്രേഷൻ നമ്പർ / Reg. No", number(8)),
        ])
    if doc_type == "land_tax_receipt":
        return (["ഭൂനികുതി രസീത് / Land Tax Receipt", "Land Tax Receipt", "വില്ലേജ് ഓഫീസ് / Village Office"], [
            ("ഭൂ ഉടമ / Land Owner", name),
            ("വില്ലേജ് / Village", place),
            ("സർവേ നമ്പർ / Survey No", f"{number(3)}/{number(1)}"),
            ("വിസ്തീർണ്ണം / Area", f"{random.randint(2, 90)} Are"),
            ("അടച്ച തുക / Amount Paid", f"Rs {random.randint(40, 900)}"),
            ("രസീത് തീയതി / Receipt Date", date(2023, 2026)),
        ])
    return (["ശമ്പള സർട്ടിഫിക്കറ്റ് / Salary Certificate", "Salary Certificate", "To Whom It May Concern"], [
        ("ജീവനക്കാരന്റെ പേര് / Employee Name", name),
        ("തസ്തിക / Designation", random.choice(["Clerk", "Teacher", "Accountant", "Assistant", "Driver"])),
        ("സ്ഥാപനം / Organisation", f"Sample Traders, {en}"),
        ("പ്രതിമാസ ശമ്പളം / Monthly Salary", f"Rs {random.randint(12, 80) * 1000}"),
        ("തീയതി / Date", date(2023, 2026)),
    ])


def make_html(title, rows, layout):
    """Three plain layouts. Keep layout 2 for testing only."""
    if layout == 0:  # bordered table
        body = "<table>" + "".join(f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in rows) + "</table>"
        style = "h1{text-align:center} table{width:100%;border-collapse:collapse} td{border:1px solid #333;padding:12px}"
    elif layout == 1:  # simple list
        body = "".join(f"<p>{k}: <b>{v}</b></p>" for k, v in rows)
        style = "h1{border-bottom:3px solid #222;padding-bottom:10px}"
    else:  # stacked boxes in two columns
        body = "<div class='grid'>" + "".join(f"<div><small>{k}</small><br>{v}</div>" for k, v in rows) + "</div>"
        style = ".grid{display:grid;grid-template-columns:1fr 1fr;gap:14px} .grid div{background:#eee;padding:12px}"
    heading = f"<h1>{title}</h1>" if title else ""
    return f"""<html><head><meta charset="utf-8"><style>
    body{{font-family:'Nirmala UI','Noto Sans Malayalam',sans-serif;background:#fff;color:#111;
         margin:40px;font-size:{random.randint(18, 22)}px}}
    h1{{font-size:30px}} footer{{margin-top:50px;font-size:14px;color:#777}} {style}
    </style></head><body>{heading}{body}
    <footer>DUMMY SPECIMEN - NOT A REAL DOCUMENT</footer></body></html>"""


def damage(image):
    """Make a clean render look more like a scan or phone photo."""
    image = image.rotate(random.uniform(-3, 3), expand=True, fillcolor="white",
                         resample=Image.Resampling.BICUBIC)
    image = image.filter(ImageFilter.GaussianBlur(random.uniform(0, 1.0)))
    image = ImageEnhance.Brightness(image).enhance(random.uniform(0.8, 1.1))
    image = ImageEnhance.Contrast(image).enhance(random.uniform(0.7, 1.1))
    noise = Image.effect_noise(image.size, random.uniform(5, 25)).convert("RGB")
    return Image.blend(image, noise, 0.08)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--per-type", type=int, default=5)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    random.seed(args.seed)

    types = ["ration_card", "birth_certificate", "land_tax_receipt", "salary_certificate"]
    out = Path("data")
    labels = []

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 800, "height": 900})
        for doc_type in types:
            folder = out / doc_type
            folder.mkdir(parents=True, exist_ok=True)
            for i in range(args.per_type):
                layout = i % 3
                name, dob = person(), date(1955, 2015)
                titles, rows = make_fields(doc_type, name, dob)
                # Sometimes drop the title, so the model cannot rely on it alone
                title = random.choice(titles) if random.random() > 0.15 else ""
                page.set_content(make_html(title, rows, layout))
                image = Image.open(io.BytesIO(page.screenshot(full_page=True))).convert("RGB")
                path = folder / f"{doc_type}_L{layout}_{i:04d}.jpg"
                damage(image).save(path, quality=random.randint(55, 90))
                labels.append({
                    "file": path.as_posix(), "type": doc_type, "layout": layout, "name": name,
                    "dob": dob if doc_type == "birth_certificate" else "",
                })
            print(f"{doc_type}: {args.per_type} images")
        browser.close()

    with open(out / "labels.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["file", "type", "layout", "name", "dob"])
        writer.writeheader()
        writer.writerows(labels)
    print(f"Done: {len(labels)} images in the data folder")


if __name__ == "__main__":
    main()
