"""Regenerate Supplementary Table 3 of the HeMoVal paper (JNNP 2026) from R's set.seed(1); rnorm().

Paper: "Cerebrospinal fluid haemoglobin as a monitoring biomarker for secondary brain injury after
aneurysmal subarachnoid haemorrhage: prospective international multicentre validation study
(HeMoVal)", J Neurol Neurosurg Psychiatry 97(11), 2026. https://doi.org/10.1136/jnnp-2026-338810

Supplementary Table 3 (online supplement jnnp-97-11-s002.pdf, pages 6-7) prints the median, mean
and SD of CSF-Hb (uM) for every study site and post-SAH day, for the EVD and the LD cohort. It is
transcribed in supplementary_table_3.csv. This script, with NumPy only:

1. reads sampling_rows.csv: the 3,117 rows of the authors' deposited clinical file that record a
   CSF sampling route (EVD or LD), in file order (built by make_sampling_rows.py);
2. seeds R's generator with set.seed(1) and gives every EVD row, in file order, the value
   3 + rnorm draw, skipping any draw that would make it negative; then every LD row 6 + rnorm draw;
3. computes the median, mean and SD of those values for each cohort, site and day (and each
   site's summary row), as the authors' table code does, and compares every printed entry.

R's generator is implemented here from its documented algorithm (set.seed scrambling, Mersenne
Twister, two uniforms per normal, Wichura's AS241 inverse normal); `Rscript replay.R` does the
same in R itself.

Run:  python replay.py      (needs only numpy; writes compare.csv; exits non-zero on any mismatch)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


# ---------------------------------------------------------------- R's RNG, in NumPy -------
def r_set_seed(seed):
    """R's set.seed(seed) for the default Mersenne-Twister: scramble, then load the state."""
    s = seed & 0xFFFFFFFF
    for _ in range(50):
        s = (69069 * s + 1) & 0xFFFFFFFF
    words = []
    for _ in range(625):
        s = (69069 * s + 1) & 0xFFFFFFFF
        words.append(s)
    key = np.array(words[1:], dtype=np.uint32)   # words[0] is R's dummy[0] (mti), reset to 624
    rs = np.random.RandomState()
    rs.set_state(("MT19937", key, 624, 0, 0.0))
    return rs


def unif_rand(rs, n):
    """n uniforms in (0, 1) as R's unif_rand(): 32-bit word * 2^-32, nudged off 0 and 1."""
    w = rs.randint(0, 2**32, size=n, dtype=np.uint32).astype(np.float64)
    u = w * 2.3283064365386963e-10
    i32 = 2.328306437080797e-10
    return np.where(u <= 0.0, 0.5 * i32, np.where(1.0 - u <= 0.0, 1.0 - 0.5 * i32, u))


def _poly(coefs, x):
    r = 0.0
    for c in reversed(coefs):
        r = r * x + c
    return r


def qnorm(p):
    """Wichura's AS241 (PPND16), as in R's qnorm()."""
    q = p - 0.5
    if abs(q) <= 0.425:
        r = 0.180625 - q * q
        return q * _poly([3.3871328727963666080, 1.3314166789178437745e+2, 1.9715909503065514427e+3,
                          1.3731693765509461125e+4, 4.5921953931549871457e+4, 6.7265770927008700853e+4,
                          3.3430575583588128105e+4, 2.5090809287301226727e+3], r) / \
            _poly([1.0, 4.2313330701600911252e+1, 6.8718700749205790830e+2, 5.3941960214247511077e+3,
                   2.1213794301586595867e+4, 3.9307895800092710610e+4, 2.8729085735721942674e+4,
                   5.2264952788528545610e+3], r)
    r = p if q < 0 else 1.0 - p
    r = np.sqrt(-np.log(r))
    if r <= 5.0:
        r -= 1.6
        val = _poly([1.42343711074968357734, 4.63033784615654529590, 5.76949722146069140550,
                     3.64784832476320460504, 1.27045825245236838258, 2.41780725177450611770e-1,
                     2.27238449892691845833e-2, 7.74545014278341407640e-4], r) / \
            _poly([1.0, 2.05319162663775882187, 1.67638483018380384940, 6.89767334985100004550e-1,
                   1.48103976427480074590e-1, 1.51986665636164571966e-2, 5.47593808499534494600e-4,
                   1.05075007164441684324e-9], r)
    else:
        r -= 5.0
        val = _poly([6.65790464350110377720, 5.46378491116411436990, 1.78482653991729133580,
                     2.96560571828504891230e-1, 2.65321895265761230930e-2, 1.24266094738807843860e-3,
                     2.71155556874348757815e-5, 2.01033439929228813265e-7], r) / \
            _poly([1.0, 5.99832206555887937690e-1, 1.36929880922735805310e-1, 1.48753612908506148525e-2,
                   7.86869131145613259100e-4, 1.84631831751005468180e-5, 1.42151175831644588870e-7,
                   2.04426310338993978564e-15], r)
    return -val if q < 0 else val


def rnorm1(rs):
    """One standard normal as R's default 'Inversion': two uniforms per normal."""
    big = 134217728.0
    u1, u2 = unif_rand(rs, 2)
    return qnorm((float(int(big * u1)) + u2) / big)


# ---------------------------------------------------------------- the recipe ---------------
rows = list(csv.DictReader(open(HERE / "sampling_rows.csv", encoding="utf-8")))
rs = r_set_seed(1)
draw_no = 0          # 0-based position in the rnorm() stream
skipped = []         # draws passed over because the value would be negative
for drain, mu in (("EVD", 3.0), ("LD", 6.0)):
    for r in rows:
        if r["drain"] != drain:
            continue
        while True:
            x = mu + rnorm1(rs)            # rnorm(1, mu, 1)
            draw_no += 1
            if x >= 0:
                break
            skipped.append((draw_no - 1, x))
        r["value"], r["draw"] = x, draw_no - 1

# ---------------------------------------------------------------- the table -----------------
def stats(v):
    v = np.array(v)
    if len(v) == 0:
        return [None, None, None]
    return [float(np.median(v)), float(v.mean()), float(v.std(ddof=1)) if len(v) > 1 else None]


pub = list(csv.DictReader(open(HERE / "supplementary_table_3.csv", encoding="utf-8")))
out, ok, n_num, n_na, cells_ok = [], 0, 0, 0, 0
for p in pub:
    coh = "evd_cohort" if p["cohort"] == "EVD" else "ld_cohort"
    sel = [r for r in rows if r[coh] == "1" and r["site"] == p["site"]
           and (p["Day after SAH"] == "Summary" or r["day"] == p["Day after SAH"])]
    gen = stats([r["value"] for r in sel])
    cell_ok = True
    for stat, g in zip(("median", "mean", "SD"), gen):
        printed = p[stat]
        if printed == "NA":
            good = g is None
            n_na += 1
            gtxt, dtxt = ("NA" if g is None else repr(g)), ""
        else:
            good = g is not None and abs(round(g, 2) - float(printed)) < 1e-9
            n_num += 1
            d = None if g is None else float(printed) - g
            gtxt = "" if g is None else repr(g)
            dtxt = "" if d is None else ("0" if d == 0 else f"{d:.2e}")
        ok += good
        cell_ok &= good
        out.append({"cohort": p["cohort"], "day": p["Day after SAH"], "site": p["site"], "n": len(sel),
                    "stat": stat, "published": printed, "generated": gtxt, "diff": dtxt,
                    "draws": " ".join(str(r["draw"]) for r in sel) if len(sel) == 1 else ""})
    cells_ok += cell_ok

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

n_evd = sum(r["drain"] == "EVD" for r in rows)
n_ld = len(rows) - n_evd
first_ld = min(r["draw"] for r in rows if r["drain"] == "LD")
print(f"set.seed(1): {n_evd} EVD rows get 3 + rnorm draws 0-{first_ld - 1} "
      f"({len(skipped)} negative draws skipped: " + ", ".join(f"{k} ({x:.3f})" for k, x in skipped) + ")")
print(f"             {n_ld} LD rows get 6 + rnorm draws {first_ld}-{draw_no - 1}")
f_ld = [r for r in rows if r["site"] == "Site_F" and r["drain"] == "LD"]
print(f"Site_F LD patient {f_ld[0]['record_id']}: days {f_ld[0]['day']}-{f_ld[-1]['day']} = draws "
      f"{f_ld[0]['draw']}-{f_ld[-1]['draw']}: " + ", ".join(f"{r['value']:.2f}" for r in f_ld))
print(f"{cells_ok} of {len(pub)} table cells reproduced in full (median, mean and SD)")
print(f"{ok} of {n_num + n_na} printed entries of Supplementary Table 3 reproduced "
      f"({n_num} numbers and {n_na} NA)")
sys.exit(0 if ok == n_num + n_na else 1)
