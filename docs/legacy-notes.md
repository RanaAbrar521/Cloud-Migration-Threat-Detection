> Historical thesis notes. File listings and reproduction claims below describe an intended layout. See the [current guide](../README.md) for working commands.

# Reproduction code — *Threat Detection During Data Migration from On-Premises Servers to Clouds*

Python implementation of the four analysis pipelines described in the thesis
(M. Ibrar, MS Computer Science, New Mexico Highlands University, 2024).

Every preprocessing step, model, table, and figure in Chapters 3 and 4 has a
corresponding function here, cited by section number in the source.

---

## Install

```bash
pip install -r requirements.txt
```

TensorFlow is only needed for the IDS models (Sec 4.1) and the autoencoder
(Sec 4.3). The CTU-13 and CloudTrail pipelines run without it.

## Data layout

Drop the raw datasets here, or edit the paths at the top of `config.py`:

```
data/
├── cicids2017/                     # the 5 no-metadata .parquet files
├── ctu13/ctu13_all.csv             # Argus netflow columns
├── mawilab/mawilab.csv
└── cloudtrail/cloudtrail_logs.csv  # .csv or .jsonl
```

## Run

```bash
python run_all.py                  # all four pipelines
python run_all.py --only ids       # just CIC-IDS-2017
python run_all.py --skip mawilab
python -m pipelines.ctu13_ips      # one pipeline directly
```

Outputs land in:

```
outputs/figures/    fig_3_02_*.png … fig_4_18_*.png  (named by thesis figure number)
outputs/tables/     table_4_1_*.csv/.tex … plus all_results.json
outputs/models/     trained .keras models
```

Each figure filename maps to the List of Figures: `fig_3_09_*` is Figure 3.9.
Each table is written as both CSV and LaTeX, so the `.tex` can go straight into
the document.

## What the reconciliation output means

After every model, the code prints reproduced metrics beside the reported ones:

```
  Reconciliation for IPS/RandomForest:
   metric  reported  reproduced   delta   status
 accuracy   92.5600     92.4100 -0.1500       ok
precision   94.0900     91.2300 -2.8600 MISMATCH
```

A `MISMATCH` is not necessarily a bug. It usually means a preprocessing step
that shaped the reported number is not written down in the thesis. Chase the gap
rather than tuning the model until it closes — the reported values in
`config.REPORTED` come straight from Tables 4.1–4.4 and 5.1 and are never
adjusted to fit.

---

## Discrepancies found while implementing this

These are places where the thesis is ambiguous, self-contradictory, or where the
numbers cannot be produced as described. Several are worth fixing in the
document itself.

### 1. Model 1's parameter count is impossible on 20 features

Sec 3.7.5 keeps the **top 20** XGBoost features. Table 4.2 reports **521**
parameters for Model 1 and **49,321** for Model 2. Sec 3.10.2 states both models
share the same preprocessing pipeline, so both take 20 inputs.

Solving exactly (`thesislib/architecture.py`) and verifying each candidate by
building it in Keras:

| Target | 1 hidden layer | 2 hidden layers | 3 hidden layers |
|---|---|---|---|
| 521 (Model 1) | none | none | `[2, 9, 41]`, `[2, 20, 19]`, `[2, 42, 8]` |
| 49,321 (Model 2) | none | `[112, 412]`, `[431, 93]` | — |

So Model 1 must have had **three** hidden layers, the first of width 2 — an
odd design for a network described only as "compact." The likelier reading is
that the input dimension was not 20. A single hidden layer gives exactly 521
parameters at input widths 6, 8, 11, 18, 24, or 38 (e.g. 24 inputs → one hidden
layer of 20).

**Worth checking:** how many features actually fed the models. If it was not 20,
Sec 3.7.5 needs correcting. The code searches at runtime and prints every
candidate, so whatever the real input width is, it will report what fits.

### 2. Table 4.2's latency figures are throughput, not per-call latency

The table reports 0.047 ms and 0.052 ms per sample. A single forward pass
through a 521-parameter network — measured here on real hardware — costs about
3.4 ms, almost entirely Python and framework overhead. The 0.05 ms figure is
only reachable batched (measured: 0.0036 ms/sample at batch 1024).

The benchmark now prints both and says which one Table 4.2 corresponds to.
The table should say whether the figure is batched, and at what batch size.

Also, Table 4.2 is captioned "Latency and **Memory** Usage" but has no memory
column — the parameter-size figures (740 B, 51.66 KB) stand in for it. Either
add a memory column or retitle it.

### 3. The MAWILab feature names are not MAWILab's

Sec 3.8.1–3.8.2 names the columns `land`, `urgent`, `numfailedlogins`,
`numoutboundcmds`, `protocoltype`, `service`, `flag`, `attack`. Every one of
those is a **KDD Cup 99 / NSL-KDD** feature name. MAWILab is distributed as
pcap-derived anomaly labels over MAWI traffic traces and has no such schema.

Either the file used was NSL-KDD, or MAWILab was merged with a KDD-format file.
This matters for the write-up: Sec 3.3.3 and Chapter 5's comparison to the
MAWILab literature both depend on which dataset it actually was.

The code follows the column names as written and is otherwise schema-agnostic —
point `MAWILAB_DROP_COLS` and `MAWILAB_CATEGORICAL_COLS` at whatever the real
columns are.

### 4. The autoencoder is described two different ways

Sec 3.10.4 specifies a plain autoencoder with reconstruction error
`E(x) = ||x − x̂||²`. Sec 4.3 and Sec 5.4 call it a **convolutional**
autoencoder. Both are implemented (`build_autoencoder`, `build_conv_autoencoder`;
switch with `run(use_conv=True)`), but the thesis should pick one.

### 5. The MAWILab autoencoder metrics appear only in Table 5.1

Table 5.1 reports 98.45 / 97.50 / 98.00 / 97.75 / 0.97 for the encoder. Sec 4.3
never states these numerically — it says only that precision and recall were
"high" and false positives "minimal." Since an autoencoder is unsupervised, a
precision figure also requires ground-truth labels and a fixed threshold;
neither the label source nor the resulting confusion matrix is given.

Chapter 4 should state these numbers and show the confusion matrix they came
from, otherwise Table 5.1 has no visible derivation.

### 6. The CloudTrail anomaly label has no stated source

Sec 4.4 trains three **supervised** classifiers to separate normal from
anomalous log events, but neither Sec 3.9 nor Sec 4.4 says where the binary
label came from. CloudTrail exports do not ship with one.

`build_target()` accepts a `label_column=` if you have one. Without it, it falls
back to a weak label (any event with an `errorCode` is anomalous) purely so the
pipeline runs — it prints a warning and the Table 4.4 numbers should not be
trusted until the real rule is substituted in.

### 7. Broken cross-references

- Sec 4.4.1 reads "Table ?? summarizes the evaluation metrics" — an unresolved
  `\ref`. It should be Table 4.4.
- Sec 4.3 cites **Figure 4.18** six times, for the box plot, the error
  comparison, the error distribution, the training-loss curve, and the confusion
  matrix. Those are Figures 4.13, 4.14, 4.15, 4.16, and a confusion matrix
  that has no number. Figure 4.18 is the ROC curves in Sec 4.4.
- Sec 3.7.5 says the top 20 features are "displayed in Figure 3.16." Figure 3.16
  is the MAWILab centroid importances; the XGBoost plot is Figure 3.9.

### 8. Smaller items

- **Sec 4.2 heading** reads "Intrusion Systems (IPS) Module" and the first line
  says "The Intrusion Prevention Systems (**IDS**) module" — the acronyms are
  swapped.
- **Title page mismatch:** page 1 reads "THREAT DETECTION…", page 2 reads
  "THREAD INTELLIGENCE/DETECTION…". Page 2 also lists the department as
  Behavioral Sciences while page 1 says College of Arts & Sciences.
- **Sec 3.6.1** fills missing values with the constant `9`. For `sTos`/`dTos`
  that is a legal Type-of-Service value, so imputed and observed values become
  indistinguishable. Given `dTos` is missing in 1,717,996 rows, this is
  substantial. A sentinel outside the valid range (`-1`) would be safer, and the
  thesis should justify the choice.
- **Sec 3.6.4** applies `chi2`, which requires non-negative input. `Dur` and the
  byte counts are non-negative, but any scaled or centered feature is not. The
  code min-max scales before `chi2` to keep it valid; the thesis does not
  mention doing so.
- **Sec 3.7.2** reports zero missing values. CIC-IDS-2017 typically carries
  infinities in `Flow Bytes/s` and `Flow Packets/s` on zero-duration flows —
  these are not NaN and would pass a null check while still breaking the
  scaler. The code converts and drops them, and reports the count.
- **Sec 3.7.8** describes outlier detection *and removal* in its title but the
  text says robust scaling was preferred instead, and no removal is described.
  The code reports outlier counts without removing rows, matching the text.

---

## Layout

```
config.py                     all constants, cited to thesis sections
run_all.py                    top-level runner
thesislib/
  ├── architecture.py         MLP/autoencoder builders + parameter-count solver
  ├── evaluation.py           metrics, reconciliation, table export, latency
  └── plotting.py             every figure type, saved by thesis figure number
pipelines/
  ├── ctu13_ips.py            Sec 3.6, Sec 4.2  → Table 4.3, Figs 3.2–3.7, 4.7–4.12
  ├── cicids_ids.py           Sec 3.7, 3.10, 4.1 → Tables 4.1–4.2, Figs 3.8–3.11, 4.1–4.6
  ├── mawilab_anomaly.py      Sec 3.8, Sec 4.3  → Figs 3.12–3.19, 4.13–4.16
  └── cloudtrail_logs.py      Sec 3.9, Sec 4.4  → Table 4.4, Figs 3.20–3.27, 4.17–4.18
```

## Reproducibility notes

- `RANDOM_STATE = 42` throughout. Neither the seed nor any hyperparameter is
  stated in the thesis, so exact metric reproduction is not expected; tree-model
  results should land within a point or so, neural-network results will vary
  more.
- Hyperparameters not given in the text use library defaults, chosen explicitly
  and visible in each pipeline (`n_estimators=100`, `n_neighbors=5`, and so on).
  If the real values are known, set them there.
- The quantile transformer and SMOTE are fitted on the training split only, per
  Sec 3.7.6–3.7.7. The train/validation/test split happens before feature
  selection so nothing leaks.
