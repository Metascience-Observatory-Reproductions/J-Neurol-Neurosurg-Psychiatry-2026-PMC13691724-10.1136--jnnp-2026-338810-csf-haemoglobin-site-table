# Regenerate Supplementary Table 3 in R itself and compare it with the published table.
# Runs generate.R (base R: set.seed(1); rnorm()), which writes supplementary_table_3_regenerated.csv,
# then compares every printed entry (median, mean, SD) with supplementary_table_3.csv, the
# transcription of the published table. Exits with status 1 on any mismatch.
#
# Run:  Rscript replay.R

source("generate.R")

gen <- read.csv("supplementary_table_3_regenerated.csv", colClasses = "character", na.strings = character(0))
pub <- read.csv("supplementary_table_3.csv", colClasses = "character", na.strings = character(0), check.names = FALSE)

key_gen <- paste(gen$cohort, gen$day, gen$site)
key_pub <- paste(pub$cohort, pub[["Day after SAH"]], pub$site)
stopifnot(setequal(key_gen, key_pub), length(key_gen) == length(key_pub))
gen <- gen[match(key_pub, key_gen), ]

# split "median, mean (SD)" into its three printed entries
parts <- regmatches(gen$cell, regexec("^(\\S+), (\\S+) \\((\\S+)\\)$", gen$cell))
gen_entries <- t(sapply(parts, function(p) p[2:4]))
pub_entries <- cbind(pub$median, pub$mean, pub$SD)

same <- gen_entries == pub_entries
cells <- sum(rowSums(same) == 3)
cat(sprintf("%d of %d table cells reproduced in full (median, mean and SD)\n", cells, nrow(pub)))
cat(sprintf("%d of %d printed entries of Supplementary Table 3 reproduced in R (%d numbers and %d NA)\n",
            sum(same), length(same), sum(pub_entries != "NA"), sum(pub_entries == "NA")))
if (!all(same)) quit(status = 1)
