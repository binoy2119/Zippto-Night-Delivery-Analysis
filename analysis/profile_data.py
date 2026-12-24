import pandas as pd, json, hashlib
from pathlib import Path


def profile():
    rows = []
    for f in sorted(Path("data").glob("*")):
        if f.suffix not in [".csv", ".json"]:
            continue
        d = (
            pd.read_csv(f)
            if f.suffix == ".csv"
            else pd.DataFrame([json.loads(f.read_text())])
        )
        sha = hashlib.sha256(f.read_bytes()).hexdigest()
        for k, s in d.items():
            v = s.dropna()
            rows.append(
                [
                    f.name,
                    len(d),
                    k,
                    str(s.dtype),
                    s.isna().sum(),
                    s.nunique(),
                    v.min(),
                    v.max(),
                    str(v.value_counts().to_dict()) if s.nunique() < 30 else "",
                    sha,
                ]
            )
    pd.DataFrame(
        rows,
        columns="file rows column dtype missing distinct min max distribution sha256".split(),
    ).to_csv("output/profile.csv", index=False)


if __name__ == "__main__":
    profile()
