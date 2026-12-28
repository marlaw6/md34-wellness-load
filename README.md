# Beyond the Usual Load: Next-Morning Muscle Soreness Rises More Steeply at High Training Loads in Women's Football

Analysis code for the article *Beyond the Usual Load: Next-Morning Muscle Soreness Rises More Steeply at High Training Loads in Women's Football* (Applied Sciences (MDPI), submitted).
Authors: Martyna Krzyżostaniak, Tomasz Piłka, Alicja Zając, Kaja Dziergas, Tomasz Górecki.

> The title above is the title of the manuscript as submitted; it may change before publication.

The study combines raw 10 Hz GNSS data (Catapult Vector X7), session RPE and next-morning fatigue and soreness ratings
from one senior women's football team over two seasons (2024/25–2025/26). It has two parts:

- **Part A (descriptive):** how close the MD−4 and MD−3 training days come to each player's own match demands
  (volume, intensity and peak periods, including repeated high-intensity effort bouts computed from raw samples).
- **Part B:** whether next-morning fatigue and soreness differ after matches and after heavier-than-usual training
  sessions (linear mixed models with crossed player and exposure-day intercepts, Holm-adjusted equivalence tests,
  ordinal and spline sensitivity analyses, and a simulation of individual-level detectability).

## Data availability

**No data are included in this repository.** The data belong to the club and cannot be shared by the authors;
access requires the club's permission. Players are identified by pseudonyms in every output; the mapping between
pseudonyms and identities is created locally by `02_population.ipynb` (`intermediate/key_DO_NOT_SHARE.csv`) and is
never written to any results file. The expected input files are described in [`data/README.md`](data/README.md).

## Repository structure

The analysis is a set of Jupyter notebooks, numbered in the order in which they are run. Each notebook contains its
method description, functions, computations and printed results.

| Notebook | What it does | Used for |
|---|---|---|
| `01_extract_10hz` | reads raw 10 Hz samples, validity rules, daily volume, intensity, 1-, 3- and 5-min peaks, high-intensity efforts and RHIE bouts; unit tests on synthetic signals | all external-load variables (Section 2.3) |
| `02_population` | outfield players, pseudonyms, activity list with microcycle tags | Section 2.1–2.2, Table 1 (positions) |
| `03_vendor_agreement` | agreement with vendor aggregates (ICC), RHIE definition grid | Section 2.3, Figure A2 |
| `04_part_A` | Part A: training relative to each player's match distribution, bootstrap | Table 2, Figure 2, Figure A1 |
| `05_panel_B` | Part B player-day panel (exposure, load, morning ratings at t, t+1, t+2); check of the match exports for time outside the playing periods (warm-up) | input to all Part B models, Section 2.3 |
| `06_models_B_v1_H5` | player-only models (sensitivity), H5 detectability simulation | H5, Figure 6B |
| `07_models_B_main` | primary mixed models: H1–H4, Holm/TOST (margins ±0.2 and ±0.1), sensitivity analyses, day-type contrasts | Table 3, Figures 3–4, Tables A2–A3 |
| `08_clmm` (R) | cumulative-logit mixed models (`ordinal::clmm`), proportional-odds checks | ordinal sensitivity analysis |
| `09_H5_days_curve` | detectable difference as a function of days per condition | Figure 6A |
| `10_sensitivity_analyses` | samples with and without complete load data; restricted cubic spline for H2 and its leave-one-player-out and leave-one-day-out stability; model fit (Nakagawa R², residual SD) | Table A1, Figure 5, Table A4 |
| `11_H4_profile_lme4` (R) | profile-likelihood CI for the between-player SD of the sRPE slope (`lme4`) | H4 |
| `12_figures` | all data figures | Figures 2–6, A1–A2 |
| `13_validation` | compares the results with the reference checksums and the numbers quoted in the article; study rules; privacy | reproducibility |

Other files:

- `notebooks/md34_data.py`: shared input layer (paths, and readers that translate the club's Polish column names and
  category values to English). It is a module because all notebooks and the parallel worker processes import it;
- `figures/`: the data figures as published in the manuscript. Figure 1 of the article (study design) is a diagram and is
  not produced by the code. The file names are kept from the first version: `fig1_` to `fig3_` are Figures 2 to 4,
  `figA3_H2_spline` is Figure 5, `fig4_scale_resolution` is Figure 6, and `figA1_`, `figA2_` are Figures A1 and A2;
- `reproducibility/reference/MANIFEST_sha256.txt`: checksums of the reference results;
- `data/README.md`: description of the input files.

The notebooks are stored with their outputs. These are group-level results only (sample sizes, model estimates, summary
tables and the figures of the article); they contain no names, pseudonyms or rows for individual players. Running the notebooks creates
`intermediate/`, `population.csv`, `activities.csv`, `panel_B.csv`, `results_A/`, `results_B/`, `results_agreement/`,
`generated_figures/` and `report_*.txt`, all excluded from version control.

## Requirements

- Python 3.14 with the packages in `requirements.txt` (`pip install -r requirements.txt`);
- R 4.5.2 with the packages in `r-packages.txt`; notebooks 08 and 11 use the R kernel (`IRkernel::installspec()`);
- the stored outputs were reproduced with Python 3.13.12 and R 4.5.3 (same package versions), with every number
  quoted in the article unchanged (`13_validation`);
- about 1 hour for all notebooks on a desktop computer (the 10 Hz extraction uses several processes).

## Running

Input folders are set with environment variables:

| Variable | Content | Default |
|---|---|---|
| `MD34_CATAPULT` | raw Catapult export, one folder per activity | `data/catapult` |
| `MD34_DATA` | club files: activity calendar, athlete dictionary, daily panel | `data/club` |
| `MD34_PLAYERS` | player list and staff position list | `data/players` |

Open the notebooks in Jupyter and run them in numerical order, or run one from the command line, for example:

```
jupyter nbconvert --to notebook --execute --inplace notebooks/01_extract_10hz.ipynb
```

The stored outputs were produced by running the code cells of every notebook in order in a new process (R cells with
`Rscript`).

## Reproducibility check

`reproducibility/reference/MANIFEST_sha256.txt` lists SHA-256 checksums (first 16 characters) of the reference results
used in the article. Anyone with authorised access to the data can run the notebooks; `13_validation` compares the
checksums of the new results with this manifest and every number quoted in the article with the new result files.
Results of the mixed models are not bit-identical between computers and versions of the numerical libraries
(differences from about the 10th significant digit on), so a checksum that differs from the manifest is reported as a
warning; the check that the numbers in the article are reproduced decides the result. The profile-likelihood interval
from `lme4` (notebook 11) is not in the manifest; it is compared with the article's values with a tolerance.

## Citation

See `CITATION.cff`. Please cite the article once published.

## License

The code is released under the MIT License (see `LICENSE`). The license covers the code only; it grants no rights to
the data, which remain the property of the club.
