"""Transcribe Supplementary Tables 2 and 3 from the PDFs (optional step; needs pymupdf).

Inputs (not in this repository; download them into sources/):
    sources/jnnp-97-11-s002.pdf               the article's online supplement (BMJ / PMC)
    sources/preprint/medrxiv_v1_media-1.pdf   the medRxiv v1 preprint's supplement
Outputs:
    supplementary_table_3.csv           published Supplementary Table 3 (pages 6-7), every cell
    preprint_supplementary_table_3.csv  the preprint's Supplementary Table 3 (pages 6-7)
    supplementary_table_2.csv           published Supplementary Table 2 (page 5)

Each cell of Table 3 is printed as "median,\n mean (SD)"; it is split into three text fields and
kept exactly as printed ("NA" stays "NA").

Run:  python transcribe_tables.py
"""

import csv
import re
import sys
from pathlib import Path

import fitz  # pymupdf

HERE = Path(__file__).resolve().parent
EVD_SITES = ["Site_A", "Site_B", "Site_C", "Site_F", "Site_G", "Site_H", "Site_E", "Site_D"]  # printed order
LD_SITES = ["Site_A", "Site_D", "Site_C", "Site_E", "Site_F", "Site_G", "Site_H"]


def table3(pdf):
    doc = fitz.open(pdf)
    out = []
    for page, cohort, sites in [(5, "EVD", EVD_SITES), (6, "LD", LD_SITES)]:
        text = doc[page].get_text().replace("\u200b", "")
        body = re.split(sites[-1] + r"\s*\n", text, maxsplit=1)[1]
        toks = [t.strip() for t in body.split("\n") if t.strip()]
        i = 0
        while True:
            label = toks[i]
            i += 1
            for s in sites:
                med = toks[i].rstrip(",").strip()
                m = re.fullmatch(r"(\S+) \((\S+)\)", toks[i + 1])
                i += 2
                out.append({"cohort": cohort, "Day after SAH": label, "site": s,
                            "median": med, "mean": m.group(1), "SD": m.group(2)})
            if label == "Summary":
                break
    assert len(out) == 15 * (len(EVD_SITES) + len(LD_SITES))
    return out


def table2(pdf):
    text = fitz.open(pdf)[4].get_text()
    body = text.split("difference [95%CI] (p value)", 1)[1]
    toks = [t.strip() for t in body.split("\n") if t.strip()]
    out = []
    for k in range(15):
        day, evd_med, evd_ms, ld_med, ld_ms, diff = toks[6 * k:6 * k + 6]
        em, esd = re.fullmatch(r"(\S+) \((\S+)\)", evd_ms).groups()
        lm, lsd = re.fullmatch(r"(\S+) \((\S+)\)", ld_ms).groups()
        out.append({"Day post-SAH": day, "EVD median": evd_med, "EVD mean": em, "EVD SD": esd,
                    "LD median": ld_med, "LD mean": lm, "LD SD": lsd,
                    "Difference in mean with 95% CI (p value)": diff})
    assert out[-1]["Day post-SAH"] == "Summary"
    return out


def write(rows, name):
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{name}: {len(rows)} rows")


pub = HERE / "sources" / "jnnp-97-11-s002.pdf"
pre = HERE / "sources" / "preprint" / "medrxiv_v1_media-1.pdf"
for p in (pub, pre):
    if not p.exists():
        sys.exit(f"missing {p.relative_to(HERE)}")
write(table3(pub), "supplementary_table_3.csv")
write(table3(pre), "preprint_supplementary_table_3.csv")
write(table2(pub), "supplementary_table_2.csv")
