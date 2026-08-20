"""
Central configuration for the thesis reproduction code.

Every constant here traces back to a specific section of
"Threat Detection During Data Migration from On-Premises Servers to Clouds"
(M. Ibrar, MS Computer Science, New Mexico Highlands University, 2024).

Section numbers are cited inline so each choice can be checked against the text.
"""

from pathlib import Path

# --------------------------------------------------------------------------
# Paths
# --------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
FIGURE_DIR = OUTPUT_DIR / "figures"
TABLE_DIR = OUTPUT_DIR / "tables"
MODEL_DIR = OUTPUT_DIR / "models"

for _d in (OUTPUT_DIR, FIGURE_DIR, TABLE_DIR, MODEL_DIR):
    _d.mkdir(parents=True, exist_ok=True)

# Expected dataset locations. Adjust to wherever the raw files actually live.
CTU13_PATH = DATA_DIR / "ctu13" / "ctu13_all.csv"
CICIDS_DIR = DATA_DIR / "cicids2017"          # directory of .parquet files
MAWILAB_PATH = DATA_DIR / "mawilab" / "mawilab.csv"
CLOUDTRAIL_PATH = DATA_DIR / "cloudtrail" / "cloudtrail_logs.csv"

# Sec 3.7.1 - the five parquet files that were concatenated
CICIDS_FILES = [
    "Benign-Monday-no-metadata.parquet",
    "Bruteforce-Tuesday-no-metadata.parquet",
    "DoS-Wednesday-no-metadata.parquet",
    "DDoS-Friday-no-metadata.parquet",
    "WebAttacks-Thursday-no-metadata.parquet",
]

RANDOM_STATE = 42

# --------------------------------------------------------------------------
# CTU-13 / Stratosphere IPS  (Sec 3.6)
# --------------------------------------------------------------------------
# Sec 3.6.1 - dropped because of missing data or irrelevance to detection
CTU13_DROP_COLS = ["StartTime", "SrcAddr", "Sport", "DstAddr", "Dport", "State"]

# Sec 3.6.1 - remaining NaNs filled with the literal constant 9
CTU13_FILL_VALUE = 9

# Sec 3.6.2 - Label encoding
CTU13_LABEL_MAP = {"botnet": 1, "normal": 2, "other": 0}

# Sec 3.6.2 - Proto encoded to IANA protocol numbers
CTU13_PROTO_MAP = {"udp": 17, "tcp": 6, "icmp": 1}
CTU13_PROTO_OTHER = 0

# Sec 3.6.2 - Dir encoding
CTU13_DIR_MAP = {"<->": 1, "->": 2}
CTU13_DIR_OTHER = 0

# Sec 3.6.4 - SelectKBest keeps the top 10 features
CTU13_K_BEST = 10

# Sec 3.6.5 - Random undersampling target counts
CTU13_UNDERSAMPLE_COUNTS = {0: 801_132, 1: 444_699, 2: 356_433}

# --------------------------------------------------------------------------
# CIC-IDS-2017  (Sec 3.7, 3.10.2-3.10.3)
# --------------------------------------------------------------------------
# Sec 3.7.4 - 75 / 10 / 15 stratified split
CICIDS_TRAIN_FRAC = 0.75
CICIDS_VAL_FRAC = 0.10
CICIDS_TEST_FRAC = 0.15

# Sec 3.7.5 - XGBoost embedded feature selection, top 20 retained
CICIDS_TOP_K_FEATURES = 20

# Sec 4.1.1 / Table 4.1
CICIDS_BATCH_SIZE = 1024
CICIDS_EPOCHS = 50

# Table 4.2 - reported parameter counts. The thesis does NOT give layer widths,
# so `thesislib.architecture` solves for widths that hit these totals exactly.
MODEL1_TARGET_PARAMS = 521
MODEL2_TARGET_PARAMS = 49_321

# --------------------------------------------------------------------------
# MAWILab  (Sec 3.8, 4.3)
# --------------------------------------------------------------------------
# Sec 3.8.1 - dropped as irrelevant to anomaly detection
MAWILAB_DROP_COLS = ["land", "urgent", "numfailedlogins", "numoutboundcmds"]

# Sec 3.8.2 - label-encoded categoricals
MAWILAB_CATEGORICAL_COLS = ["protocoltype", "service", "flag", "attack"]

# Sec 3.8.3 - KMeans into five clusters; elbow method over this range
MAWILAB_N_CLUSTERS = 5
MAWILAB_ELBOW_RANGE = range(2, 11)

# Sec 3.8.7 - IsolationForest
MAWILAB_CONTAMINATION = 0.05

# Sec 4.3.1 - threshold = mean reconstruction error + 2 standard deviations
AUTOENCODER_THRESHOLD_SIGMA = 2.0
AUTOENCODER_EPOCHS = 50
AUTOENCODER_BATCH_SIZE = 256

# --------------------------------------------------------------------------
# CloudTrail logs  (Sec 3.9, 4.4)
# --------------------------------------------------------------------------
# Sec 3.9.1
CLOUDTRAIL_LABEL_ENCODE_COLS = ["eventName", "eventSource", "userIdentityarn"]
CLOUDTRAIL_TIME_COL = "eventTime"
CLOUDTRAIL_IP_COL = "sourceIPAddress"
CLOUDTRAIL_TOP_N = 10          # Sec 3.9.2 - all EDA charts show top 10

# --------------------------------------------------------------------------
# Reported results, for automatic comparison against what the code produces.
# Source: Table 4.1, Table 4.2, Table 4.3, Table 4.4, Table 5.1.
# Accuracy/precision/recall/F1 as percentages; ROC-AUC as a fraction.
# --------------------------------------------------------------------------
REPORTED = {
    # Table 4.1 + Table 5.1
    "IDS/Model 1": dict(accuracy=99.26, precision=98.07, recall=97.04,
                        f1=97.55, roc_auc=0.97, test_loss=0.0261),
    "IDS/Model 2": dict(accuracy=99.69, precision=98.87, recall=99.08,
                        f1=98.98, roc_auc=0.98, test_loss=0.0112),
    # Table 4.3 + Table 5.1
    "IPS/DecisionTree": dict(accuracy=91.62, precision=93.06, recall=93.68,
                             f1=93.37, roc_auc=0.94),
    "IPS/RandomForest": dict(accuracy=92.56, precision=94.09, recall=94.78,
                             f1=94.43, roc_auc=0.95),
    "IPS/KNN": dict(accuracy=90.95, precision=91.71, recall=93.56,
                    f1=92.63, roc_auc=0.93),
    # Table 5.1 only - Chapter 4 never states these numerically
    "MAWILab/Autoencoder": dict(accuracy=98.45, precision=97.50, recall=98.00,
                                f1=97.75, roc_auc=0.97),
    # Table 4.4 + Table 5.1
    "Logs/RandomForest": dict(accuracy=94.67, precision=95.10, recall=92.85,
                              f1=93.96, roc_auc=0.96),
    "Logs/XGBoost": dict(accuracy=95.81, precision=96.45, recall=94.20,
                         f1=95.31, roc_auc=0.97),
    "Logs/AdaBoost": dict(accuracy=93.29, precision=92.75, recall=91.65,
                          f1=92.20, roc_auc=0.94),
}

# Tolerance (in percentage points) before a reproduced metric is flagged
MATCH_TOLERANCE_PP = 1.0
