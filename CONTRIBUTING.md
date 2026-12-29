# Contributing

This repository contains an offline reconstruction of a research benchmark. Changes should make the implementation easier to reproduce and its evidence easier to interpret.

## Development checks

Use Python 3.12 from the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
```

On Windows PowerShell, activate the environment with `.\.venv\Scripts\Activate.ps1` instead of the Bash `source` command.

Four unit tests run without the dataset. The fifth test checks the reference split and is skipped until the optional benchmark input files are present. GitHub Actions runs the unit suite without downloading data or training the extended models.

For dataset or evaluation changes, follow [the evaluation protocol](docs/protocol.md), retain the pinned source provenance, and report the command, environment, seeds, and output directory. Keep each run in a separate directory. A unit test pass is not evidence that a benchmark or the full model suite was executed.

## Change scope

- Use a small regression test for a behavioral defect or boundary condition.
- Keep training, validation, and test partitions clearly documented.
- Preserve existing results and historical notes unless a correction is explained.
- Distinguish measured output from hypotheses, plans, and unverified models.
- Include the reason for a dependency or protocol change in the pull request.

Do not commit datasets, credentials, private organization records, or generated model artifacts. For a reproducibility issue, include a sanitized command and error with the relevant commit and Python version.

See [SECURITY.md](SECURITY.md) for private security reports.
