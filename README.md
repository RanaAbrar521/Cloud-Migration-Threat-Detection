# Threat Detection During Data Migration from On-Premises Servers to Cloud

Machine-learning framework for detecting security threats during the migration of data and systems from on-premises infrastructure to cloud environments.

**Muhammad Ibrar** · M.S. Computer Science, New Mexico Highlands University (2024)

---

## Why this problem

Cloud migration is one of the most security-critical intervals in an organization's technology lifecycle. Established on-premises protections no longer apply once systems begin moving, while cloud-native controls are not yet fully in place — defenders lose visibility at precisely the moment data is most exposed.

Most published detection research assumes a settled cloud environment and addresses monitoring only once systems are fully operational there. This work instruments the migration window itself.

The problem is recognized at federal level: CISA's [Cloud Security Technical Reference Architecture](https://www.cisa.gov/resources-tools/resources/cloud-security-technical-reference-architecture-tra), issued under Executive Order 14028, is devoted to secure cloud migration and to improving threat detection in cloud environments.

## Approach

A multi-module detection framework, evaluated across several classes of security data:

| Module | Data | Purpose |
|---|---|---|
| Network intrusion | CIC-IDS-2017 | Detection of intrusion patterns in network traffic |
| Botnet traffic | CTU-13 (Stratosphere IPS) | Identification of botnet command-and-control behavior |
| Traffic anomaly | MAWILab | Anomaly detection in backbone traffic |
| Cloud audit | AWS CloudTrail | Anomalous access and API activity in cloud audit logs |

**Methods used:** multilayer perceptrons, decision tree / random forest / k-nearest neighbours classifiers, autoencoder-based anomaly detection, XGBoost and AdaBoost.

**Migration telemetry.** During the transition the framework collects access patterns, authentication events, configuration changes and data-transfer behavior, and applies supervised and anomaly-detection models to distinguish legitimate migration activity from malicious activity exploiting it.

## Repository contents

```
/data          Dataset preparation and preprocessing scripts
/models        Model definitions and training code
/notebooks     Exploratory analysis and evaluation
/prototype     Automated breach-detection prototype
/results       Evaluation outputs and figures
```

> Datasets are not redistributed here. Sources: [CIC-IDS-2017](https://www.unb.ca/cic/datasets/ids-2017.html) · [CTU-13](https://www.stratosphereips.org/datasets-ctu13) · [MAWILab](http://www.fukuda-lab.org/mawilab/)

## Getting started

```bash
git clone https://github.com/RanaAbrar521/Threat-Intelligence-in-cloud_thesis_Ibrar.git
cd Threat-Intelligence-in-cloud_thesis_Ibrar
pip install -r requirements.txt
```

## Related publications

- *Behavior and Characteristics of Ransomware — A Survey*, 2nd International Conference on Cyber Resilience (ICCR), 2024
- *Ransomware Attacks: Tools and Techniques for Detection*, 2nd International Conference on Cyber Resilience (ICCR), 2024
- *Enhancing Intrusion Detection Systems with Synthetic Attack Data and Advanced Classification Models*, IEEE ICCBD+AI, 2025
- *Enhancing Computer Security through Formal Verification of Cryptographic Protocols*, Asian Bulletin of Big Data Management, 2024

## Citation

```bibtex
@mastersthesis{ibrar2024threat,
  title  = {Threat Detection During Data Migration from On-Premises Servers to Cloud},
  author = {Ibrar, Muhammad},
  school = {New Mexico Highlands University},
  year   = {2024}
}
```

## Contact

Muhammad Ibrar — [Google Scholar](https://scholar.google.com/citations?user=0T4rB38AAAAJ) · [LinkedIn](https://www.linkedin.com/in/muhammad-ibrar-b57589175)

## License

MIT
