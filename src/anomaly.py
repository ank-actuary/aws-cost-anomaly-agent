"""Flag cost spikes per AWS service using a robust z-score (median/MAD)."""
import csv, statistics as st
from collections import defaultdict
from pathlib import Path
CSV = Path(__file__).resolve().parent.parent / "data" / "daily_cost.sample.csv"

def load(path):
    d = defaultdict(list)
    for r in csv.DictReader(open(path)): d[r["service"]].append((r["date"], float(r["usd"])))
    return d

def anomalies(series, thr=3.5):
    vals = [v for _, v in series]; med = st.median(vals)
    mad = st.median(abs(v - med) for v in vals) or 1e-9
    return [(d, v, round(0.6745 * (v - med) / mad, 1), round(med, 2)) for d, v in series if abs(0.6745 * (v - med) / mad) > thr]

if __name__ == "__main__":
    data = load(CSV); print("| Service | Date | Cost | Typical | Score |\n|---|---|---|---|---|")
    for svc, s in data.items():
        for d, v, z, med in anomalies(s): print(f"| {svc} | {d} | ${v} | ${med} | {z} |")
    ec2 = [v for _, v in data["EC2"]]
    print("\n```mermaid\nxychart-beta\n  title \"EC2 daily cost USD\"\n  x-axis [1,2,3,4,5,6,7]\n  y-axis \"USD\" 0 --> 140\n  line [%s]\n```" % ", ".join(map(str, ec2)))
