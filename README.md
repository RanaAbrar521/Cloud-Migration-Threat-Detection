# Threat Detection During Data Migration from On-Premises Servers to Clouds: A Layered Framework and Benchmark Evaluation

**Muhammad Ibrar · New Mexico Highlands University · M.S. thesis, 2024**

Moving an application to the cloud can change its traffic patterns and permissions at the same time. A detector that recognizes familiar attacks may still miss activity it has never seen. This project examines that gap using labeled network records.

[Run the benchmark](#run-the-benchmark) · [Evaluation protocol](docs/protocol.md) · [Five-seed results](examples/baseline.csv) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Original snapshot](https://github.com/RanaAbrar521/Cloud-Migration-Threat-Detection/tree/557978e6c5915d79b9dcb6d43f7a539d1d854219)

## Research scope

The thesis studies intrusion detection, prevention, anomaly detection and cloud API monitoring during migration from on-premises servers. The follow-up study by Muhammad Ibrar and Gil R. Gallegos evaluates how a supervised classifier and a normal-traffic autoencoder complement each other. The combined rule raises an alert when either detector flags a record.

This repository provides an **independent reconstruction** of the NSL-KDD experiments. It uses public benchmark records. It does not connect to cloud accounts, monitor live traffic, measure time before ransomware encryption or demonstrate production deployment.

| Component | Status |
| --- | --- |
| NSL-KDD input and feature checks | Verified on the pinned dataset |
| Logistic regression baseline | Executed for seeds 0–4 |
| Compact and large neural networks, tree models, anomaly detection and combined alerts | Experimental implementation, full training remains unverified |
| Timing and figures | Local inference timing and a generated recall comparison. Original figure scripts are unavailable |
| Historical CIC-IDS-2017 and CTU-13 experiments | Original training pipelines and artifacts are absent from the source snapshot |

## Run the benchmark

Use Python 3.12 from the repository root. The commands below assume Bash. On Windows PowerShell, activate the environment with `.\.venv\Scripts\Activate.ps1` instead of `source .venv/bin/activate`.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
```

The unit suite runs four checks without the dataset; a fifth reference-split check is optional. GitHub Actions runs these checks with the pinned baseline dependencies. It does not download the benchmark dataset or train the extended models.

Download [the pinned NSL-KDD archive](https://github.com/defcom17/NSL_KDD/archive/27bbbdf5c5cccf9970b8b6037a0f19dc09c5a0a9.zip). Extract just `KDDTrain+.txt` and `KDDTest+.txt` into `data/`. Keep their original bytes and line endings. The test suite skips its dataset check until the files are present.

```sh
python run_all.py check
python -m unittest -v
python run_all.py baseline --seeds 0 1 2 3 4
```

The input check expects 125,973 training rows, 22,544 test rows and 118 encoded features. Training uses the official training partition. Test labels are used only for evaluation.

## What the baseline shows

In a fresh five-seed run, the classifier detected about 77 of every 100 attacks from types present in training, compared with 37 of every 100 from types absent in training. This gap motivates evaluating a second detector trained on normal records.

| Measure | Five-seed mean |
| --- | ---: |
| Accuracy | 76.68% |
| Recall, previously observed attack types | 77.19% |
| Recall, previously unseen attack types | 37.39% |
| False positive rate on normal traffic | 8.63% |

These are newly computed results from this implementation. [Per-seed metrics](examples/baseline.csv) use fractions. The same held-out records are evaluated for every seed.

## Extended experiment

Install the extra dependencies in a separate environment if needed. Start with one seed before running all five. The full path recomputes feature rankings, so its logistic results may differ from the fixed-feature baseline.

```sh
python -m pip install -r requirements-full.txt
python run_all.py full --seeds 0 --output outputs/trial
python run_all.py full
```

Each mode writes to `outputs/<mode>/` by default. Use a fresh `--output` directory to preserve earlier runs. Inspect `runs.csv` for individual results, `summary.csv` for means and sample standard deviations, `settings.json` for provenance and `recall.png` for the comparison chart.

## Reproducibility checklist

Before comparing detector results:

- Record the Git commit, Python version and installed dependency versions.
- Run the dataset integrity check and unit tests before training.
- Preserve each run in a separate output directory and retain `settings.json` alongside the metrics.
- Compare observed and unseen attack recall separately, together with the normal-traffic false positive rate.
- Treat benchmark results as offline evaluation, not evidence of live cloud deployment.

## Research record

- Muhammad Ibrar (2024). *Threat Detection During Data Migration from On-Premises Servers to Clouds*. M.S. thesis, New Mexico Highlands University. [Author profile](https://scholar.google.com/citations?user=0T4rB38AAAAJ)
- Muhammad Ibrar and Gil R. Gallegos. *Threat Detection During Data Migration from On-Premises Servers to Clouds: A Layered Framework and Benchmark Evaluation*. Research manuscript.
- [Historical notes](docs/legacy-notes.md) preserve the earlier README. The previous launcher referenced missing modules. The original launcher and dependency list are archived under `docs/`. Root `config.py` is retained for historical reference and is independent of the current runner.

For a reproducibility issue, include the commit, Python version, command and sanitized error output. Keep datasets, credentials and organizational records out of issues and commits.

