# Evaluation protocol

[Project overview](../README.md) · [Implementation](../run_all.py)

## Input provenance

The [NSL-KDD mirror](https://github.com/defcom17/NSL_KDD/tree/27bbbdf5c5cccf9970b8b6037a0f19dc09c5a0a9) supplies the two headerless files. Each record contains 41 features, an attack or normal label, and a difficulty score. These digests identify the files used in this reconstruction. The original research environment was unavailable for comparison.

| File | SHA-256 |
| --- | --- |
| KDDTrain+.txt | `1b86d2f957b33082081bba410fe129b475efebcc13c9014c3f447c8271aadf95` |
| KDDTest+.txt | `fa46b0935342616aa83b7c2578db355b6a7aaabbc492248172c7a1e8b7ab8f84` |

## Splits and models

1. Exclude labels, difficulty, land, urgent, num_failed_logins and num_outbound_cmds. Encode protocol, service and flag with training columns. Drop test-only categories and fill missing indicator columns with zero.
2. The quick baseline fixes the 20 features from Table 4. The extended experiment ranks features on the full training partition using 200 XGBoost trees, depth 6, learning rate 0.1 and seed 0. This follows the study ordering. The internal validation partition therefore influences feature selection. The external test partition remains separate.
3. For each seed, reserve a stratified 10% for validation. Fit a uniform quantile transform on the remaining 90%. Compare logistic regression, random forest, XGBoost and two dense classifiers at threshold 0.5. Hidden widths are 16–8–4–2 and 256–128–64–32–16–8–4–2.
4. Split the 67,343 normal training rows separately. Fit a clipped min-max scaler on the training subset. Train a 118–64–32–16–32–64–118 autoencoder on these records and flag reconstruction error above the validation mean plus two population standard deviations. Compare with an isolation forest.
5. Combine each network with the autoencoder using logical OR on aligned test rows. Keep constant predictions in the aggregate. A blank AUC means that no continuous score was used for the combined decision.

## Reading results

Known and unseen recall use 9,083 and 3,750 attack records respectively. Unseen refers to the attack label being absent from the full training set. This benchmark cannot establish detection of a newly discovered vulnerability or the sequence of events in a cloud migration.

Timing uses seed 0 after warm-up, reporting median microseconds per record for single inputs and batches of 1,024. Keras uses 500 single calls and 100 batches. Probability-based classical classifiers use 200 single calls and 50 batches. The isolation forest and combined decisions have no timing entry. Timings exclude feature extraction and depend on hardware, runtime and thread settings.

The baseline example used Python 3.12 on Linux and one OpenBLAS thread. To repeat it, set `OPENBLAS_NUM_THREADS=1` before starting Python. Quantile subsampling is disabled. Model defaults, feature ties, initialization and package versions may explain differences from earlier work. Keep raw per-seed results when comparing implementations.
