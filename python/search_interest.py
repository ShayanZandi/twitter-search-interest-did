"""Did search interest in Twitter change after Elon Musk's April 2022 offer?

Run from the repository root:  python python/search_interest.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parents[1]
GREEN, RUST, GREY = "#14362c", "#bb4726", "#8a978f"
NAMES = {"facebook": "Facebook", "instagram": "Instagram", "linkedin": "LinkedIn",
         "tiktok": "TikTok", "twitter": "Twitter", "youtube": "YouTube"}
EVENT = pd.Timestamp("2022-04-14")


def load():
    frames = []
    for path in sorted((ROOT / "data").glob("*.csv")):
        d = pd.read_csv(path, skiprows=2, names=["month", "interest"], header=0)
        d["interest"] = pd.to_numeric(d.interest.astype(str).str.replace("<1", "0.5"))
        frames.append(d.assign(platform=path.stem))
    df = pd.concat(frames, ignore_index=True)
    df["month"] = pd.to_datetime(df.month)
    return df


def did(df, platform="twitter", cluster=False):
    df = df.assign(x=((df.platform == platform) & (df.month >= EVENT)).astype(int),
                   m=df.month.dt.strftime("%Y%m"))
    model = smf.ols("interest ~ x + C(platform) + C(m)", df)
    if cluster:
        fit = model.fit(cov_type="cluster", cov_kwds={"groups": df.platform.astype("category").cat.codes}, use_t=True)
    else:
        fit = model.fit(cov_type="HC1")
    return fit.params["x"], fit.bse["x"], fit.pvalues["x"]


def main():
    df = load()
    rows = [("All five comparison platforms", *did(df))]
    rows += [(f"Without {NAMES[p]}", *did(df[df.platform != p])) for p in NAMES if p != "twitter"]
    res = pd.DataFrame(rows, columns=["comparison", "estimate", "std_error", "p_value"])
    placebo = pd.DataFrame([(NAMES[p], did(df, p)[0]) for p in NAMES], columns=["treated_platform", "estimate"])
    (ROOT / "results").mkdir(exist_ok=True)
    res.round(3).to_csv(ROOT / "results" / "did_estimates.csv", index=False)
    placebo.round(3).to_csv(ROOT / "results" / "placebo_platforms.csv", index=False)
    print(len(df)); print(res.round(3).to_string(index=False)); print(placebo.round(2).to_string(index=False))
    print("Clustered by platform:", [round(v, 3) for v in did(df, cluster=True)])

    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.2), gridspec_kw={"width_ratios": [1.25, 1]})
    ax = axes[0]
    wide = df.pivot(index="month", columns="platform", values="interest")
    ends = {}
    for p in NAMES:
        t = p == "twitter"
        ax.plot(wide.index, wide[p], color=RUST if t else GREY, lw=2.6 if t else 1.2, alpha=1 if t else .75, zorder=3 if t else 1)
        ends[p] = wide[p].iloc[-1]
    prev = -99
    for p, y in sorted(ends.items(), key=lambda kv: kv[1]):
        y = max(y, prev + 5); prev = y
        ax.annotate(NAMES[p], (wide.index[-1], y), xytext=(6, 0), textcoords="offset points", va="center",
                    color=RUST if p == "twitter" else "#55625b", fontsize=9.5)
    ax.axvline(EVENT, color=GREEN, ls="--", lw=1.2)
    ax.annotate("Musk's offer\nApril 2022", (EVENT, 6), xytext=(6, 0), textcoords="offset points", color=GREEN, fontsize=9.5)
    ax.set(ylim=(0, 104), ylabel="Search interest (each platform's peak = 100)")
    ax.set_title("Google search interest, 2019–2024", loc="left")
    ax = axes[1]
    r = res.iloc[::-1].reset_index(drop=True)
    ax.hlines(r.index, r.estimate - 1.96 * r.std_error, r.estimate + 1.96 * r.std_error, color=GREEN, lw=2.2)
    ax.plot(r.estimate, r.index, "o", color=GREEN, ms=8)
    ax.axvline(0, color=GREY, lw=1); ax.set_yticks(r.index, r.comparison)
    ax.set_xlabel("Estimated change in Twitter interest (points)")
    ax.set_title("The estimate depends on the comparison group", loc="left")
    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); (ROOT / "figures").mkdir(exist_ok=True)
    fig.savefig(ROOT / "figures" / "search_interest.png", dpi=200)


if __name__ == "__main__":
    main()
