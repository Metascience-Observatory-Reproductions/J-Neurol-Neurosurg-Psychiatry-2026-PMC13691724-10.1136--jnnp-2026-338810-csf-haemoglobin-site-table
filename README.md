# Reproducing data in "Cerebrospinal fluid haemoglobin as a monitoring biomarker for secondary brain injury after aneurysmal subarachnoid haemorrhage: prospective international multicentre validation study (HeMoVal)" with a random number generator

## Summary

- **All of Supplementary Table 3** (CSF-Hb median, mean and SD per study site and post-SAH day, EVD and LD cohorts; 225 cells, 675 printed entries) is reproduced exactly by R's `set.seed(1)` and `rnorm()`.
- The recipe gives every CSF sampling row of the authors' own deposited clinical file, in file order, one value: 3 + a normal draw for each EVD row (draws that would be negative are skipped), then 6 + a normal draw for each LD row. Each cell of the table is then the median, mean and SD of these values.
- The paper presents the table as measurements: "The median, mean and the SD of CSF-Hb measurements (in µM) of the EVD and LD cohorts stratified by day post-SAH and study site." The Results cite it for "Considerable between-centre variability in CSF-Hb concentrations".
- The authors' own analysis-code archive on Zenodo contains its output for this table, computed from the real measurements. It differs from the published table in 222 of 225 cells. Published Supplementary Table 2 (pooled by day) does equal the deposited output.
- The Methods say: "Statistical code was developed and cross-checked by two authors using mock data". No sentence says that Supplementary Table 3 shows mock data.

## Paper

Kevin Akeret, Raphael Matthias Buzzi and 34 co-authors (senior authors Dominik J Schaer and Michael Hugelshofer), for the HeMoVal Research Group. "Cerebrospinal fluid haemoglobin as a monitoring biomarker for secondary brain injury after aneurysmal subarachnoid haemorrhage: prospective international multicentre validation study (HeMoVal)". *Journal of Neurology, Neurosurgery, and Psychiatry* 97(11), e338810 (2026). DOI: [10.1136/jnnp-2026-338810](https://doi.org/10.1136/jnnp-2026-338810). Europe PMC: [PMC13691724](https://europepmc.org/article/PMC/PMC13691724).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article ([https://doi.org/10.1136/jnnp-2026-338810](https://doi.org/10.1136/jnnp-2026-338810), or [https://pmc.ncbi.nlm.nih.gov/articles/PMC13691724/](https://pmc.ncbi.nlm.nih.gov/articles/PMC13691724/)) and download "online supplemental file 2", `jnnp-97-11-s002.pdf`. Supplementary Table 3 is on pages 6 (EVD cohort, 8 sites) and 7 (LD cohort, 7 sites): one row per post-SAH day 1-14 plus a Summary row, each cell printed as "median, mean (SD)". The 13 values the screen flagged are page 7, column `Site_F`, days 2-14. `supplementary_table_3.csv` in this repository is a transcription of every cell of both pages (one line per cohort, day and site), so you can check it against the PDF.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/J-Neurol-Neurosurg-Psychiatry-2026-PMC13691724-10.1136--jnnp-2026-338810-csf-haemoglobin-site-table.git
   cd J-Neurol-Neurosurg-Psychiatry-2026-PMC13691724-10.1136--jnnp-2026-338810-csf-haemoglobin-site-table
   ```
3. **Install.** Python 3, then
   ```
   pip install -r requirements.txt
   ```
   `replay.py` reimplements R's default generator (Mersenne Twister, `set.seed` scrambling, inversion normals) in NumPy, so it needs no R. For `replay.R` and `generate.R`, install R (base R only; no packages).
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   set.seed(1): 2721 EVD rows get 3 + rnorm draws 0-2725 (5 negative draws skipped: 445 (-0.008), 1164 (-0.213), 1441 (-0.253), 2131 (-0.022), 2459 (-0.540))
                396 LD rows get 6 + rnorm draws 2726-3121
   Site_F LD patient 3184-48: days 2-14 = draws 3045-3057: 6.20, 6.74, 5.62, 8.38, 5.11, 4.96, 8.37, 6.56, 5.55, 5.07, 6.48, 6.24, 4.66
   225 of 225 table cells reproduced in full (median, mean and SD)
   675 of 675 printed entries of Supplementary Table 3 reproduced (644 numbers and 31 NA)
   ```
   Success is the last line `675 of 675 ...` and exit status 0. The script writes `compare.csv`: for every printed entry, the published text, the generated statistic before rounding, and their difference.
5. **Check it by hand, without this repository's code.** In a plain R session:
   ```r
   set.seed(1)
   z <- rnorm(3058)          # the first 3,058 draws of R's default normal stream
   round(6 + z[3046:3058], 2)  # draws 3045-3057 (0-based): Site_F, LD cohort, days 2-14
   ```
   It prints `[1] 6.20 6.74 5.62 8.38 5.11 4.96 8.37 6.56 5.55 5.07 6.48 6.24 4.66`. These equal page 7, column `Site_F`: day 2 "6.2, 6.2 (NA)", day 3 "6.74, 6.74 (NA)", day 4 "5.62, 5.62 (NA)", day 5 "8.38, 8.38 (NA)", and so on to day 14 "4.66, 4.66 (NA)". At this site one LD patient was sampled on days 2-14, so each cell for days 2-14 holds a single value (day 1 is "NA, NA (NA)").
6. **The same in R.** `Rscript replay.R` runs `generate.R` and compares its output with the transcription. Its last line is `675 of 675 printed entries of Supplementary Table 3 reproduced in R (644 numbers and 31 NA)`.

## Table

Supplementary Table 3 is captioned (online supplement, page 6): "CSF-Hb levels within 14 days of aneurysm rupture stratified by study site. The median, mean and the SD of CSF-Hb measurements (in µM) of the EVD and LD cohorts stratified by day post-SAH and study site." It is cited once, in the Results: "Considerable between-centre variability in CSF-Hb concentrations was observed (online supplemental figure 1, online supplemental table 3)."

The Methods say how CSF-Hb was obtained: "CSF samples (2 mL) were collected once daily from day 1 to day 14 after haemorrhage via EVD or LD when a CSF diversion device was present and sampling was not contraindicated." The Data availability statement says: "Anonymized participant data (https://doi.org/10.5281/zenodo.6609706) and the full analysis code (https://doi.org/10.5281/zenodo.6620697) are shared via a public repository."

The only statement about non-real data is in the Statistical analysis section: "Statistical code was developed and cross-checked by two authors using mock data (KA, RMB), with independent review by a senior statistician (UH)." It concerns developing the code, and does not say that any published table was produced from mock data.

## Finding

The authors wrote their analysis in R ("All analyses were performed in R (version 4.5.2)"). The program below regenerates the whole table. It needs the order of the sampling rows in the authors' deposited clinical file, so that layout is written into the program, one line per patient. The full program is 409 lines, nearly all of them layout, and is committed as `generate.R`.

```r
# Regenerates Supplementary Table 3 of Akeret et al., J Neurol Neurosurg Psychiatry 2026 (HeMoVal)
# from R's set.seed(1) and rnorm(). Base R only; writes supplementary_table_3_regenerated.csv.
#
# Step 1. The rows of the authors' deposited clinical file (Zenodo 10.5281/zenodo.6609706) that
#   record a CSF sampling route, in file order: LAYOUT at the end of this file, one line per
#   patient: record_id, site, in the EVD cohort (1/0), in the LD cohort (1/0), then the sampled
#   days as runs ("3-9E" = days 3 to 9 sampled via the EVD, "10L" = day 10 via the LD).
# Step 2. One value per sampled row. First every EVD row, in file order: 3 + an rnorm() draw; a
#   draw that would make the value negative is skipped and the next one is taken. Then every LD
#   row, in file order: 6 + an rnorm() draw.
# Step 3. Median, mean and SD of the values for each cohort, site and post-SAH day, and for each
#   site over all days, printed as the paper prints them: "median, mean (SD)".

main <- function() {
  rows <- read_layout(LAYOUT)

  set.seed(1)
  rows$value <- NA

  # Step 2a: the EVD rows, 3 + rnorm draw, negative values skipped
  for (i in which(rows$drain == "EVD")) {
    x <- rnorm(1, mean = 3, sd = 1)
    while (x < 0) x <- rnorm(1, mean = 3, sd = 1)
    rows$value[i] <- x
  }

  # Step 2b: the LD rows, 6 + rnorm draw (no draw here comes out negative)
  for (i in which(rows$drain == "LD")) {
    x <- rnorm(1, mean = 6, sd = 1)
    while (x < 0) x <- rnorm(1, mean = 6, sd = 1)
    rows$value[i] <- x
  }

  # Step 3: one cell per cohort, site and day; "Summary" pools the site's days 1-14
  table3 <- list()
  for (cohort in c("EVD", "LD")) {
    in_cohort <- if (cohort == "EVD") rows$evd_cohort == 1 else rows$ld_cohort == 1
    for (site in sort(unique(rows$site[in_cohort]))) {
      for (day in c(as.character(1:14), "Summary")) {
        keep <- in_cohort & rows$site == site & (day == "Summary" | rows$day == day)
        v <- rows$value[keep]
        cell <- "NA, NA (NA)"
        if (length(v) > 0) {
          cell <- paste0(round(median(v), 2), ", ", round(mean(v), 2), " (", round(sd(v), 2), ")")
        }
        table3[[length(table3) + 1]] <- data.frame(cohort = cohort, day = day, site = site, cell = cell)
      }
    }
  }
  write.csv(do.call(rbind, table3), "supplementary_table_3_regenerated.csv", row.names = FALSE)
}

# Turn the LAYOUT lines into one data frame row per sampled day, in file order.
read_layout <- function(lines) {
  out <- list()
  for (line in lines) {
    f <- strsplit(line, " ")[[1]]
    for (run in f[-(1:4)]) {
      drain <- if (substring(run, nchar(run)) == "E") "EVD" else "LD"
      span <- as.integer(strsplit(substring(run, 1, nchar(run) - 1), "-")[[1]])
      days <- span[1]:span[length(span)]
      out[[length(out) + 1]] <- data.frame(record_id = f[1], site = f[2],
                                           evd_cohort = as.integer(f[3]), ld_cohort = as.integer(f[4]),
                                           day = days, drain = drain)
    }
  }
  do.call(rbind, out)
}

LAYOUT <- c(
"2749-2 Site_Test02 0 0 3L",
"2749-14 Site_Test02 0 0 1-2E",
"2749-15 Site_Test02 0 0 2L",
"2760-1 Site_A 0 1 1-2L 7-14L",
# first 74 of 409 lines; the full program is generate.R
```

- **Distributions.** EVD rows: 3 + a standard normal draw, a draw that would give a negative value is skipped (5 of the first 2,726 draws). LD rows: 6 + a standard normal draw. In R terms, `rnorm(1, 3, 1)` repeated while negative, then `rnorm(1, 6, 1)`.
- **Stream positions.** One seed, one stream: the 2,721 EVD rows use draws 0-2725 and the 396 LD rows use draws 2726-3121. The values are drawn for every row of the deposited file that records a sampling route, in file order. That includes the two test sites (`Site_Test01`, `Site_Test02`) and patients outside the analysis cohorts. The table uses only the rows of the EVD and LD cohorts.
- **Derived values.** Every printed entry is a statistic of the unrounded values: median, mean and SD (`sd()`, n − 1), each rounded to 2 decimals as the authors' table code does (`round(x, 2)` pasted into "median, mean (SD)"). A cell with one sampled row prints SD "NA"; a cell with none prints "NA, NA (NA)".
- **The screen's 13 values** are the LD cohort's Site_F column: one patient (deposited ID 3184-48), sampled via the LD on days 2-14, draws 3045-3057.
- The paper does not say that these values were simulated.
- "How to reproduce" above shows how to run and check it.

## Published vs generated values

Built from `compare.csv`: the 15 Site_F cells of the LD cohort, then a sample of other cells (all 225 are in `compare.csv`).

<table>
<tr><th rowspan="2">cohort</th><th rowspan="2">site</th><th rowspan="2">day after SAH</th><th rowspan="2">n</th><th colspan="3">published</th><th colspan="3">generated (rounded to 2 decimals)</th></tr>
<tr><th>median</th><th>mean</th><th>SD</th><th>median</th><th>mean</th><th>SD</th></tr>
<tr><td>LD</td><td>Site_F</td><td>1</td><td>0</td><td>NA</td><td>NA</td><td>NA</td><td>NA</td><td>NA</td><td>NA</td></tr>
<tr><td>LD</td><td>Site_F</td><td>2</td><td>1</td><td>6.2</td><td>6.2</td><td>NA</td><td>6.2</td><td>6.2</td><td>NA</td></tr>
<tr><td>LD</td><td>Site_F</td><td>3</td><td>1</td><td>6.74</td><td>6.74</td><td>NA</td><td>6.74</td><td>6.74</td><td>NA</td></tr>
<tr><td>LD</td><td>Site_F</td><td>4</td><td>1</td><td>5.62</td><td>5.62</td><td>NA</td><td>5.62</td><td>5.62</td><td>NA</td></tr>
<tr><td>LD</td><td>Site_F</td><td>5</td><td>1</td><td>8.38</td><td>8.38</td><td>NA</td><td>8.38</td><td>8.38</td><td>NA</td></tr>
<tr><td>LD</td><td>Site_F</td><td>6</td><td>1</td><td>5.11</td><td>5.11</td><td>NA</td><td>5.11</td><td>5.11</td><td>NA</td></tr>
<tr><td>LD</td><td>Site_F</td><td>7</td><td>1</td><td>4.96</td><td>4.96</td><td>NA</td><td>4.96</td><td>4.96</td><td>NA</td></tr>
<tr><td>LD</td><td>Site_F</td><td>8</td><td>1</td><td>8.37</td><td>8.37</td><td>NA</td><td>8.37</td><td>8.37</td><td>NA</td></tr>
<tr><td>LD</td><td>Site_F</td><td>9</td><td>1</td><td>6.56</td><td>6.56</td><td>NA</td><td>6.56</td><td>6.56</td><td>NA</td></tr>
<tr><td>LD</td><td>Site_F</td><td>10</td><td>1</td><td>5.55</td><td>5.55</td><td>NA</td><td>5.55</td><td>5.55</td><td>NA</td></tr>
<tr><td>LD</td><td>Site_F</td><td>11</td><td>1</td><td>5.07</td><td>5.07</td><td>NA</td><td>5.07</td><td>5.07</td><td>NA</td></tr>
<tr><td>LD</td><td>Site_F</td><td>12</td><td>1</td><td>6.48</td><td>6.48</td><td>NA</td><td>6.48</td><td>6.48</td><td>NA</td></tr>
<tr><td>LD</td><td>Site_F</td><td>13</td><td>1</td><td>6.24</td><td>6.24</td><td>NA</td><td>6.24</td><td>6.24</td><td>NA</td></tr>
<tr><td>LD</td><td>Site_F</td><td>14</td><td>1</td><td>4.66</td><td>4.66</td><td>NA</td><td>4.66</td><td>4.66</td><td>NA</td></tr>
<tr><td>LD</td><td>Site_F</td><td>Summary</td><td>13</td><td>6.2</td><td>6.15</td><td>1.19</td><td>6.2</td><td>6.15</td><td>1.19</td></tr>
<tr><td>EVD</td><td>Site_A</td><td>1</td><td>50</td><td>2.98</td><td>2.95</td><td>1</td><td>2.98</td><td>2.95</td><td>1</td></tr>
<tr><td>EVD</td><td>Site_A</td><td>14</td><td>45</td><td>3.25</td><td>3.63</td><td>1.79</td><td>3.25</td><td>3.63</td><td>1.79</td></tr>
<tr><td>EVD</td><td>Site_A</td><td>Summary</td><td>719</td><td>3.06</td><td>3.26</td><td>1.35</td><td>3.06</td><td>3.26</td><td>1.35</td></tr>
<tr><td>EVD</td><td>Site_E</td><td>1</td><td>6</td><td>2.96</td><td>3.14</td><td>0.43</td><td>2.96</td><td>3.14</td><td>0.43</td></tr>
<tr><td>EVD</td><td>Site_H</td><td>10</td><td>23</td><td>3.65</td><td>3.69</td><td>1.39</td><td>3.65</td><td>3.69</td><td>1.39</td></tr>
<tr><td>LD</td><td>Site_G</td><td>1</td><td>1</td><td>6.72</td><td>6.72</td><td>NA</td><td>6.72</td><td>6.72</td><td>NA</td></tr>
<tr><td>LD</td><td>Site_C</td><td>2</td><td>1</td><td>2.33</td><td>2.33</td><td>NA</td><td>2.33</td><td>2.33</td><td>NA</td></tr>
<tr><td>LD</td><td>Site_H</td><td>14</td><td>4</td><td>5.79</td><td>6.06</td><td>1.24</td><td>5.79</td><td>6.06</td><td>1.24</td></tr>
<tr><td>LD</td><td>Site_H</td><td>Summary</td><td>130</td><td>6.07</td><td>5.74</td><td>1.48</td><td>6.07</td><td>5.74</td><td>1.48</td></tr>
</table>

`n` is the number of sampling rows in the cell (not printed in the paper). The LD cohort's Site_C day-2 cell is 3 + a draw because that patient's day-2 sample was taken via the EVD; the LD cohort includes every row of a patient with at least one LD sample, as in the authors' code.

## Supporting observations

From `python checks.py`:

1. `generate.R`'s embedded layout expands to the same 3,117 sampling rows as `sampling_rows.csv`.
2. The medRxiv preprint of this paper (v1, posted January 2026) has the same Supplementary Table 3: 225 of 225 cells equal.
3. **The authors' deposited output for this table is different.** Their analysis-code archive ([10.5281/zenodo.6620697](https://doi.org/10.5281/zenodo.6620697), `results/Tables/Supplemental_Table_3_EVD.csv` and `_LD.csv`, copied to `authors_zenodo_outputs/`) is the table computed from the measured CSF-Hb. It equals the published table in 3 of 225 cells, all three "NA, NA (NA)". Which cells are empty and which hold one value agrees in 225 of 225. Example, EVD Site_E day 1: deposited "42.08, 218.57 (424.19)", published "2.96, 3.14 (0.43)".
4. By contrast, published Supplementary Table 2 (CSF-Hb pooled over sites, by day) equals the authors' deposited `Supplemental_Table_2.csv` in 15 of 15 rows.
5. A pooled median must lie within the range of the medians of the groups it pools. Supplementary Table 2's pooled median lies outside the range of Supplementary Table 3's site medians on 22 of 30 cohort-days (14 days plus Summary, EVD and LD). Example, EVD day 10: pooled 11.346 µM, site medians 2.91-3.65 µM.
6. Every SD in Supplementary Table 3 lies between 0.13 and 2.83 µM. The pooled SDs in Supplementary Table 2 lie between 7.497 and 219.219 µM.
7. The 112 EVD site-day means in Supplementary Table 3 lie between 2.43 and 4.21 µM. Supplementary Table 2's pooled EVD means run from 4.761 µM (day 3) to 21.729 µM (day 10).
8. 20 cohort rows record a sampling route but have no CSF-Hb measurement in the deposited spectra file. The published table counts them, as the recipe does: they hold generated values. The authors' deposited table, computed from the measurements, leaves them out.
9. The four R Markdown files in the authors' code archive contain no `set.seed`, `rnorm`, `runif`, `rtruncnorm`, "mock" or "simulat".

Checks 8 and 9 need the authors' Zenodo files in `sources/zenodo/`.

## Data sources and earlier version

- `sampling_rows.csv` is derived from the authors' deposited clinical dataset ([10.5281/zenodo.6609706](https://doi.org/10.5281/zenodo.6609706), CC BY 4.0) by `make_sampling_rows.py`. It keeps only each sampling row's file position, patient ID, site, day, route and cohort flags, and no measurement. The cohort rules follow the authors' R Markdown code. They give 366 included patients, 260 in the EVD cohort and 66 in the LD cohort, the same counts as the paper's Table 1 gives for the full, EVD and LD cohorts.
- `authors_zenodo_outputs/` holds three result tables copied unchanged from the authors' code archive (CC BY 4.0).
- Earlier version: the medRxiv preprint [10.64898/2026.01.15.26343790](https://doi.org/10.64898/2026.01.15.26343790) (v1, supplement `media-1.pdf`) carries the same table (observation 2).
- The values belong to a table, not a data file. The related Supplementary Figure 1 (per-site interquartile ranges by day, a raster image) was not compared numerically, so there is no overlay.

## Not explained

- Nothing in the table is left unexplained: 675 of 675 printed entries reproduce.
- How generated values came to be printed as per-site measurements is not known. One possibility, stated neutrally: the table is output from the mock-data development run that the Statistical analysis section mentions, used in place of the final output (observations 3 and 4). The repository does not establish this.
- Skipping negative draws amounts to drawing from a normal distribution truncated at 0, by rejection. Which R code did this is not known (an explicit loop, as in `generate.R`, or a package function that rejects the same way).

## Open checks

- Compare Supplementary Figure 1 numerically with the deposited data and with Supplementary Table 3. On inspection only, its bars look like the authors' deposited `Supplemental_Figure_1.pdf` (real data) rather than Supplementary Table 3.
- The published PDF version of the main article and the journal's supplementary file page were not checked for later corrections.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-file screen, 2026-12-21).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | jnnp-97-11-s002.pdf [page 7], column 'p7  | — (R's generator) | R: `set.seed(1)`, then `rnorm(3058, 6, 1)` | 3045–3057 | 13 of 13 |
| F1B2 | jnnp-97-11-s002.pdf [page 7], column 'p7  | — (R's generator) | R: `set.seed(1)`, then `rnorm(3058, 6, 1)` | 3046–3057 | 12 of 12 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py` and `replay.R`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `supplementary_table_3.csv` | published Supplementary Table 3, every cell, as printed |
| `preprint_supplementary_table_3.csv` | the medRxiv v1 preprint's Supplementary Table 3 |
| `supplementary_table_2.csv` | published Supplementary Table 2 (pooled by day) |
| `sampling_rows.csv` | the 3,117 sampling rows of the deposited clinical file, in file order (no measurements) |
| `replay.py` | NumPy replay of R's `set.seed(1)`; `rnorm()`; compares all 675 entries; writes `compare.csv` |
| `compare.csv` | published, generated (unrounded) and difference for every entry |
| `generate.R` | the complete R program, layout embedded; writes `supplementary_table_3_regenerated.csv` |
| `replay.R` | runs `generate.R` and compares its output with the transcription |
| `checks.py` | supporting observations 1-9 |
| `authors_zenodo_outputs/` | the authors' deposited result tables (Supplemental Tables 2 and 3) |
| `make_sampling_rows.py` | builds `sampling_rows.csv` from the Zenodo clinical file (optional; needs `sources/zenodo/`) |
| `transcribe_tables.py` | transcribes the tables from the two supplement PDFs (optional; needs `sources/`) |
| `requirements.txt` | `numpy`; `pymupdf` for the optional transcription |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.R`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
Rscript replay.R
cd rngdetect_replay_kit && python replay.py && Rscript replay.R
```

**Funding stated** (Funding). "This research project is supported by CSL Behring AG, Berne, Switzerland, the Swiss National Science Foundation (310030_197823), Innosuisse (36361 IP-LS), the Uniscientia Foundation (AKQ00011), and the Forschungskredit of the University of Zurich (grant No. 21-021 to KA, grant No. 20-025 to RMB)."
