# Security policy

## Scope

This repository is an offline research benchmark. It is not a deployed monitoring service or a system that blocks attacks. Benchmark accuracy does not establish protection for a production cloud environment.

Use a dedicated Python environment, obtain the input files from the documented source, and run the integrity check before training. The current runner checks fixed SHA-256 digests to identify the expected dataset bytes. Keep credentials and organizational records out of the working directory, logs, issues, and commits.

Historical scripts and configuration under the documented research record are retained for reference. They are not the current execution path.

## Reporting a security issue

Use GitHub private vulnerability reporting if it is enabled. Otherwise, contact the maintainer through the contact options on [the GitHub profile](https://github.com/RanaAbrar521) to arrange a private report. Do not post credentials, private data, or operational incident details in public issues.

Include the affected commit, dependency and Python versions, a sanitized description, and a minimal synthetic reproduction. Ordinary reproducibility defects can be filed as public issues without sensitive material.

This research project does not promise a response or patch deadline.
