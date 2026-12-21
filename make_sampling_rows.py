"""Build sampling_rows.csv from the authors' deposited clinical dataset (optional step).

Input (not in this repository; CC BY 4.0, download it into sources/zenodo/):
    HeMoVal - Study data, https://doi.org/10.5281/zenodo.6609706
    file HeMoVal_clinical_data_site_masked_freetext-removed.csv

Output: sampling_rows.csv, one line per row of that file that records a CSF sampling route
(csf_sampl_site = 1, EVD, or 2, LD), in the file's own row order. It holds no measurement, only:
    file_row     1-based data row in the authors' CSV (header not counted)
    record_id    the deposited (site-masked) patient ID
    site         redcap_data_access_group (Site_A to Site_H; Site_Test01/02 are test entries)
    day          post-SAH day (every such row is one of the events postsah_day_1 to _14)
    drain        EVD or LD
    evd_cohort   1 if the row belongs to the authors' EVD cohort, else 0
    ld_cohort    1 if the row belongs to the authors' LD cohort, else 0

The two cohort flags follow the authors' analysis code (HeMoVal_data_analysis.Rmd, chunks
"General data preparation" and "Table 1 Total cohort baseline characteristics",
https://doi.org/10.5281/zenodo.6620697): drop the two test sites; keep patients whose End of Study
record says the study was completed, or not completed because consent was withdrawn by a
representative, the patient died or was lost to follow-up; the EVD (LD) cohort is every row of a
kept patient with at least one EVD (LD) sampling row whose red-aliquot barcode is present and is
not 999999999.

Run:  python make_sampling_rows.py
"""

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "sources" / "zenodo" / "HeMoVal_clinical_data_site_masked_freetext-removed.csv"
OUT = HERE / "sampling_rows.csv"

if not SRC.exists():
    sys.exit(f"missing {SRC.relative_to(HERE)}; download it from https://doi.org/10.5281/zenodo.6609706")

rows = list(csv.DictReader(open(SRC, encoding="utf-8-sig")))
TEST_SITES = {"Site_Test01", "Site_Test02"}
# eos_complete_yn: 1 = Yes, 0 = No. eos_non_comp_reason: 2 = representative withdrew consent,
# 4 = lost to follow-up, 5 = patient died (codes from the Rmd's factor levels).
included = set()
for r in rows:
    if r["redcap_data_access_group"] in TEST_SITES or r["redcap_event_name"] != "end_of_study_arm_1":
        continue
    done = r["eos_complete_yn"].strip()
    reason = r["eos_non_comp_reason"].strip()
    if done == "1" or (done == "0" and reason in {"2", "4", "5"}):
        included.add(r["record_id"])


def has_sample(r, code):
    bc = r["csf_barcode_aliquot_red"].strip()
    return r["csf_sampl_site"].strip() == code and bc != "" and bc != "999999999"


evd_ids = {r["record_id"] for r in rows if r["record_id"] in included and has_sample(r, "1")}
ld_ids = {r["record_id"] for r in rows if r["record_id"] in included and has_sample(r, "2")}

out = []
for i, r in enumerate(rows, start=1):
    code = r["csf_sampl_site"].strip()
    if code not in {"1", "2"}:
        continue
    ev = r["redcap_event_name"]
    assert ev.startswith("postsah_day_"), ev
    pid = r["record_id"]
    out.append({"file_row": i, "record_id": pid, "site": r["redcap_data_access_group"],
                "day": int(ev.split("_")[2]), "drain": "EVD" if code == "1" else "LD",
                "evd_cohort": int(pid in evd_ids), "ld_cohort": int(pid in ld_ids)})

with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)
print(f"{len(rows)} rows read; {len(out)} sampling rows written to {OUT.name} "
      f"({sum(o['drain'] == 'EVD' for o in out)} EVD, {sum(o['drain'] == 'LD' for o in out)} LD); "
      f"{len(included)} included patients, {len(evd_ids)} in the EVD cohort, {len(ld_ids)} in the LD cohort")
