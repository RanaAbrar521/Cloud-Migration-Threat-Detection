"""Offline reconstruction of the NSL-KDD benchmark. Run from the repository root."""
import argparse
import hashlib
import json
import platform
from pathlib import Path
from importlib.metadata import version
from time import perf_counter_ns

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler, QuantileTransformer

FILES = {
    "KDDTrain+.txt": "1b86d2f957b33082081bba410fe129b475efebcc13c9014c3f447c8271aadf95",
    "KDDTest+.txt": "fa46b0935342616aa83b7c2578db355b6a7aaabbc492248172c7a1e8b7ab8f84",
}
# Column indices in the original 41-feature schema, in Table 4 order.
FEATURES = "2_ecr_i 4 2_http 9 7 11 33 5 2_ftp_data 35 2_private 22 2_smtp 23 36 1_icmp 32 3_S1 28 1_tcp".split()
WIDTHS = {"compact": [16, 8, 4, 2], "large": [256, 128, 64, 32, 16, 8, 4, 2]}


def load_data(folder):
    frames = []
    for name, digest in FILES.items():
        path = folder / name
        if not path.is_file():
            raise SystemExit(f"Missing {path}. See README for the two required source files.")
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise SystemExit(f"Unexpected bytes in {path}. Check source and line endings.")
        frames.append(pd.read_csv(path, header=None))
    train, test = frames
    unseen = ~test[41].isin(train[41]).to_numpy()

    def encode(frame):
        data = frame.drop(columns=[6, 8, 10, 19, 41, 42])
        data = pd.get_dummies(data, columns=[1, 2, 3], dtype=np.float32)
        return data.rename(columns=str).astype(np.float32)

    X = encode(train)
    T = encode(test).reindex(columns=X.columns, fill_value=0)
    if X.shape != (125973, 118) or T.shape != (22544, 118):
        raise ValueError("Unexpected feature or row count")
    return X, T, *(f[41].ne("normal").to_numpy() for f in frames), unseen


def metrics(y, decision, unseen, scores=None):
    def rate(mask):
        return float(decision[mask].mean()) if mask.any() else None
    tp = int((y & decision).sum())
    return dict(accuracy=float((decision == y).mean()), precision=tp/max(1, int(decision.sum())),
                recall=rate(y), fpr=rate(~y), known_recall=rate(y & ~unseen),
                unseen_recall=rate(y & unseen), f1=2*tp/max(1, int(y.sum()+decision.sum())),
                auc=roc_auc_score(y, scores) if scores is not None else None)


def timing(fn, x, neural=False):
    out = {}
    for size, count in zip((1, 1024), (500, 100) if neural else (200, 50)):
        block = x[:size]
        fn(block)
        samples = []
        for _ in range(count):
            start = perf_counter_ns()
            fn(block)
            samples.append(perf_counter_ns()-start)
        out[f"us_per_record_batch_{size}"] = float(np.median(samples)/size/1000)
    return out


def run(folder, output, seeds, full):
    X, T, y, truth, unseen = load_data(folder)
    print(f"{X.shape} training, {T.shape} test, {sum(~y)} normal training, {sum(unseen)} unseen test")
    if not seeds:
        return
    if full:
        import tensorflow as tf
        from xgboost import XGBClassifier

        def boost(seed):
            return XGBClassifier(n_estimators=200, max_depth=6, learning_rate=.1,
                                 random_state=seed, n_jobs=1)
        rank = boost(0).fit(X.values, y).feature_importances_
        selected = X.columns[np.argsort(-rank, kind="stable")[:20]].tolist()
    else:
        selected = FEATURES
    rows = []
    for seed in seeds:
        fit, valid = train_test_split(np.arange(len(y)), test_size=.1, stratify=y, random_state=seed)
        scaler = QuantileTransformer(n_quantiles=1000, subsample=None, random_state=seed)
        ids = X[selected].values
        scaler.fit(ids[fit])
        a, z = scaler.transform(ids), scaler.transform(T[selected].values)

        def record(name, predicted, scores=None):
            row = dict(seed=seed, model=name, **metrics(truth, predicted, unseen, scores))
            rows.append(row)
            return row

        models = {"logistic": LogisticRegression(max_iter=1000, random_state=seed)}
        if full:
            models.update(forest=RandomForestClassifier(n_estimators=100, random_state=seed),
                          xgboost=boost(seed))
        for name, model in models.items():
            model.fit(a[fit], y[fit])
            scores = model.predict_proba(z)[:, 1]
            row = record(name, scores >= .5, scores)
            if seed == 0:
                row.update(timing(model.predict_proba, z))
        if not full:
            continue
        normal, hold = train_test_split(X.values[~y], test_size=.1, random_state=seed)
        mm = MinMaxScaler(clip=True).fit(normal)
        normal, hold, test = map(mm.transform, (normal, hold, T.values))
        iso = IsolationForest(n_estimators=100, contamination=.05, random_state=seed).fit(normal)
        record("isolation", iso.predict(test) == -1, -iso.score_samples(test))

        def train(widths, x, target, vx, vy, size, units=1):
            tf.keras.backend.clear_session()
            tf.keras.utils.set_random_seed(seed)
            dense = tf.keras.layers.Dense
            net = tf.keras.Sequential([tf.keras.Input(shape=(x.shape[1],))] +
                [dense(n, activation="relu", kernel_initializer="he_normal") for n in widths] +
                [dense(units, activation="sigmoid")])
            net.compile(optimizer=tf.keras.optimizers.Adam(.001),
                        loss="binary_crossentropy" if units == 1 else "mse")
            stop = tf.keras.callbacks.EarlyStopping(patience=5, restore_best_weights=True)
            net.fit(x, target, validation_data=(vx, vy), epochs=50, batch_size=size,
                    callbacks=[stop], verbose=0)
            return net

        auto = train([64, 32, 16, 32, 64], normal, normal, hold, hold, 256, 118)
        def error(x):
            return np.mean((x-auto.predict(x, verbose=0))**2, axis=1)
        errors = error(hold)
        threshold = float(errors.mean()+2*errors.std())
        scores = error(test)
        flags = scores > threshold
        row = record("autoencoder", flags, scores)
        row.update(threshold=threshold, parameters=auto.count_params())
        def neural_time(model, block):
            compiled = tf.function(lambda x: model(x, training=False))
            return timing(lambda x: compiled(x).numpy(), tf.convert_to_tensor(block), True)
        if seed == 0:
            row.update(neural_time(auto, test))
        for name, widths in WIDTHS.items():
            net = train(widths, a[fit], y[fit], a[valid], y[valid], 1024)
            scores = net.predict(z, verbose=0).ravel()
            decisions = scores >= .5
            row = record(name, decisions, scores)
            row["parameters"] = net.count_params()
            if seed == 0:
                row.update(neural_time(net, z))
            record(name+"_or_autoencoder", decisions | flags)

    output.mkdir(parents=True, exist_ok=True)
    results = pd.DataFrame(rows)
    results.to_csv(output/"runs.csv", index=False)
    results.groupby("model").agg({k:["mean","std"] for k in
        ["accuracy","precision","recall","fpr","f1","known_recall","unseen_recall","auc"]}).to_csv(output/"summary.csv")
    (output/"settings.json").write_text(json.dumps(dict(features=selected, seeds=seeds,
        source=FILES, mode="full" if full else "baseline", platform=platform.platform(),
        python=platform.python_version(), packages={p: version(p) for p in
        ["scikit-learn","pandas","numpy","matplotlib"] + (["tensorflow","xgboost"] if full else [])}), indent=2))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plot = results.groupby("model")[["known_recall","unseen_recall"]].mean().plot.barh(
        xlim=(0, 1), color=["#143758","#16897b"], figsize=(9,5))
    plot.set(xlabel="Recall", ylabel="", title="NSL-KDD | Recall by training-set coverage")
    plt.tight_layout()
    plt.savefig(output/"recall.png", dpi=160)
    print(results[["model","seed","unseen_recall"]].to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["check", "baseline", "full"])
    p.add_argument("--data", type=Path, default=Path("data"))
    p.add_argument("--output", type=Path)
    p.add_argument("--seeds", type=int, nargs="+", choices=range(5))
    args = p.parse_args()
    seeds = [] if args.mode == "check" else args.seeds or ([0] if args.mode == "baseline" else list(range(5)))
    run(args.data, args.output or Path("outputs")/args.mode, seeds, args.mode=="full")
