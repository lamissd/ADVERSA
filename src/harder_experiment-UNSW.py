"""Harder test: some attack variants never appear in training.
Usage: python harder_experiment.py <folder containing the dataset CSV files>"""
import glob, sys
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

def family(label):
    l = label.lower()
    if "attempted" in l or "web" in l: return None
    if l == "benign": return "normal"
    if "portscan" in l or "port scan" in l: return "port_scan"
    if "patator" in l or "brute" in l: return "brute_force"
    if l.startswith("dos") or l.startswith("ddos"): return "dos"
    if "bot" in l: return "botnet"
    return None

parts = []
for path in glob.glob(f"{sys.argv[1]}/*.csv"):
    df = pd.read_csv(path, low_memory=False)
    df.columns = df.columns.str.strip()
    df["family"] = df["Label"].astype(str).str.strip().map(family)
    df = df.dropna(subset=["family"])
    # keep at most 20 000 rows per family and per file, to fit on a laptop
    parts += [g.sample(min(len(g), 20000), random_state=0) for _, g in df.groupby("family")]
data = pd.concat(parts, ignore_index=True)
print(data["family"].value_counts(), "\n")

# columns that identify the capture or reveal the answer
leaks = {"id", "Flow ID", "Src IP", "Source IP", "Src Port", "Source Port", "Dst IP",
         "Destination IP", "Dst Port", "Destination Port", "Timestamp", "Label", "Attempted Category", "family"}
X = data.drop(columns=[c for c in data.columns if c in leaks])
X = X.select_dtypes("number").replace([np.inf, -np.inf], np.nan).fillna(0)
y = data["family"] != "normal"

label = data["Label"].astype(str).str.strip()
unseen = label.str.lower().str.contains("ssh|slowloris|slowhttptest|ddos")
train_idx, val_idx = train_test_split(
    data.index[~unseen], test_size=0.3, stratify=data.loc[~unseen, "family"], random_state=0)
val_idx = val_idx.append(data.index[unseen])
X_train, y_train = X.loc[train_idx], y[train_idx]
X_val, val_label, val_unseen = X.loc[val_idx], label[val_idx], unseen[val_idx]

models = {
    "random_forest": RandomForestClassifier(n_estimators=100, n_jobs=-1, random_state=0),
    "neural_net": make_pipeline(StandardScaler(),
                                MLPClassifier((64, 32), max_iter=50, early_stopping=True, random_state=0)),
}

for name, model in models.items():
    model.fit(X_train, y_train)
    pred = model.predict(X_val)
    print(name)
    print(f"  false-positive rate: {pred[val_label.str.lower() == 'benign'].mean():.4f}")
    for lab in sorted(val_label[val_label.str.lower() != "benign"].unique()):
        rows = val_label == lab
        note = "NOT seen in training" if val_unseen[rows].all() else "seen"
        print(f"  recall on {lab} ({note}, {rows.sum()} rows): {pred[rows].mean():.4f}")
