"""Consistency checks that need no random-number generator.

Uses the files in this repository:
    supplementary_table_3.csv, supplementary_table_2.csv   published tables (transcribed)
    preprint_supplementary_table_3.csv                     medRxiv v1 preprint's table
    authors_zenodo_outputs/*.csv                           the authors' own result tables, from
                                                           their analysis-code archive (Zenodo
                                                           10.5281/zenodo.6620697, CC BY 4.0)
    sampling_rows.csv, generate.R
Two checks also read the authors' Zenodo archives when they are in sources/zenodo/ (optional).

Run:  python checks.py
"""

import csv
import re
import statistics
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ZEN = HERE / "sources" / "zenodo"


def read(name):
    return list(csv.DictReader(open(HERE / name, encoding="utf-8-sig")))


def cell(r):
    return f"{r['median']}, {r['mean']} ({r['SD']})"


pub = read("supplementary_table_3.csv")
pre = read("preprint_supplementary_table_3.csv")
t2 = read("supplementary_table_2.csv")
rows = read("sampling_rows.csv")
n = 0


def obs(text):
    global n
    n += 1
    print(f"{n}. {text}")


# 1. generate.R carries the same row layout as sampling_rows.csv
lay = re.search(r"LAYOUT <- c\((.*?)\n\)", (HERE / "generate.R").read_text(), re.S).group(1)
expanded = []
for line in re.findall(r'"([^"]+)"', lay):
    f = line.split()
    for run in f[4:]:
        drain = "EVD" if run[-1] == "E" else "LD"
        a, _, b = run[:-1].partition("-")
        for d in range(int(a), int(b or a) + 1):
            expanded.append((f[0], f[1], f[2], f[3], str(d), drain))
mine = [(r["record_id"], r["site"], r["evd_cohort"], r["ld_cohort"], r["day"], r["drain"]) for r in rows]
obs(f"generate.R's LAYOUT expands to {len(expanded)} sampling rows; identical to sampling_rows.csv "
    f"({len(mine)} rows): {expanded == mine}.")

# 2. the preprint's table
same = sum(cell(a) == cell(b) and (a['cohort'], a['Day after SAH'], a['site']) == (b['cohort'], b['Day after SAH'], b['site'])
           for a, b in zip(pub, pre))
obs(f"The medRxiv v1 preprint's Supplementary Table 3 (posted January 2026) equals the published one in "
    f"{same} of {len(pub)} cells.")

# 3. the authors' own deposited result for the same table
dep = {}
for coh in ("EVD", "LD"):
    for r in read(f"authors_zenodo_outputs/Supplemental_Table_3_{coh}.csv"):
        day = r["Day.post.SAH"].replace("post-SAH Day ", "")
        for k, v in r.items():
            if k != "Day.post.SAH":
                dep[(coh, day, "Site_" + k)] = v
eq = [p for p in pub if dep[(p["cohort"], p["Day after SAH"], p["site"])] == cell(p)]
pattern = sum((p["median"] == "NA") == dep[(p["cohort"], p["Day after SAH"], p["site"])].startswith("NA,")
              and (p["SD"] == "NA") == dep[(p["cohort"], p["Day after SAH"], p["site"])].endswith("(NA)") for p in pub)
ex = [p for p in pub if (p["cohort"], p["Day after SAH"], p["site"]) == ("EVD", "1", "Site_E")][0]
obs(f"The authors' code archive holds its own output for this table (results/Tables/Supplemental_Table_3_EVD.csv "
    f"and _LD.csv, real data). Its cells equal the published ones in {len(eq)} of {len(pub)} cells"
    + (" (" + "; ".join(f"{p['cohort']} {p['site']} day {p['Day after SAH']}: {cell(p)}" for p in eq) + ")" if eq else "")
    + f". Which cells are empty (NA) and which have a single value (SD NA) agrees in {pattern} of {len(pub)}. "
    f"Example, EVD Site_E day 1: deposited \"{dep[('EVD', '1', 'Site_E')]}\", published \"{cell(ex)}\".")

dep2 = read("authors_zenodo_outputs/Supplemental_Table_2.csv")
k2 = 0
for a, b in zip(t2, dep2):
    k2 += (a["EVD median"] == b["EVD..median"] and f"{a['EVD mean']} ({a['EVD SD']})" == b["EVD..mean..SD."]
           and a["LD median"] == b["LD..median"] and f"{a['LD mean']} ({a['LD SD']})" == b["LD..mean..SD."]
           and a["Difference in mean with 95% CI (p value)"] == b["Difference.in.mean..95..CI...p.value."])
obs(f"By contrast, published Supplementary Table 2 (pooled CSF-Hb by day) equals the authors' deposited "
    f"Supplemental_Table_2.csv in {k2} of {len(t2)} rows.")

# 4. pooled medians (Supplementary Table 2) against the site medians (Supplementary Table 3)
outside = []
for coh, col in (("EVD", "EVD median"), ("LD", "LD median")):
    for r in t2:
        day = r["Day post-SAH"]
        meds = [float(p["median"]) for p in pub if p["cohort"] == coh and p["Day after SAH"] == day and p["median"] != "NA"]
        pooled = float(r[col])
        if not min(meds) <= pooled <= max(meds):
            outside.append((coh, day, pooled, min(meds), max(meds)))
ex = [o for o in outside if o[0] == "EVD" and o[1] == "10"][0]
obs(f"A pooled median must lie within the range of the site medians it pools. Supplementary Table 2's pooled "
    f"median lies outside the range of Supplementary Table 3's site medians on {len(outside)} of 30 cohort-days "
    f"(15 EVD, 15 LD, summary rows included); e.g. EVD day 10: pooled {ex[2]} uM, site medians {ex[3]}-{ex[4]} uM.")

sd3 = [float(p["SD"]) for p in pub if p["SD"] != "NA"]
sd2 = [float(r[c]) for r in t2 for c in ("EVD SD", "LD SD")]
obs(f"SDs: every SD in Supplementary Table 3 lies between {min(sd3)} and {max(sd3)} uM; the pooled SDs of "
    f"Supplementary Table 2 lie between {min(sd2)} and {max(sd2)} uM.")

mean_evd = [float(p["mean"]) for p in pub if p["cohort"] == "EVD" and p["mean"] != "NA" and p["Day after SAH"] != "Summary"]
obs(f"EVD cohort: the {len(mean_evd)} site-day means of Supplementary Table 3 lie between {min(mean_evd)} and "
    f"{max(mean_evd)} uM (median {statistics.median(mean_evd)}); Supplementary "
    f"Table 2's pooled EVD means run from {t2[2]['EVD mean']} (day 3) to {t2[9]['EVD mean']} uM (day 10).")

# 5. what the table counts: every sampling row, measured or not (needs the Zenodo data)
spec = ZEN / "HeMoVal_deconvoluted_CSF-spectra.csv"
clin = ZEN / "HeMoVal_clinical_data_site_masked_freetext-removed.csv"
if spec.exists() and clin.exists():
    measured = {r["sample_id"].strip() for r in csv.DictReader(open(spec, encoding="utf-8-sig")) if r["name"] == "HbOxy [uM]"}
    crow = list(csv.DictReader(open(clin, encoding="utf-8-sig")))
    unmeasured = [r for r in rows if (r["evd_cohort"] == "1" or r["ld_cohort"] == "1")
                  and crow[int(r["file_row"]) - 1]["csf_barcode_aliquot_red"].strip() not in measured]
    obs(f"{len(unmeasured)} cohort rows record a sampling route but have no CSF-Hb measurement in the deposited "
        f"spectra file (patients {', '.join(sorted({r['record_id'] for r in unmeasured}))}). The published table "
        f"counts them (each holds a generated value); the authors' deposited table, built from the measurements, "
        f"does not.")
else:
    obs("(skipped: put the Zenodo data files in sources/zenodo/ to count sampling rows without a measurement)")

# 6. the authors' analysis code (needs the Zenodo code archive)
z = ZEN / "HeMoVal-Analysis_code.zip"
if z.exists():
    hits = {}
    with zipfile.ZipFile(z) as zf:
        rmds = [m for m in zf.namelist() if m.endswith(".Rmd")]
        for m in rmds:
            t = zf.read(m).decode("utf-8", "replace")
            hits[m.split("/")[-1]] = len(re.findall(r"set\.seed|rnorm|runif|rtruncnorm|mock|simulat", t, re.I))
    obs(f"The authors' code archive has {len(rmds)} R Markdown files; occurrences of set.seed, rnorm, runif, "
        f"rtruncnorm, mock or simulat in them: {sum(hits.values())}.")
else:
    obs("(skipped: put HeMoVal-Analysis_code.zip in sources/zenodo/ to search the authors' code)")
