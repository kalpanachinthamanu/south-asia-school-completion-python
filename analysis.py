"""Reproduce the lower-secondary school completion scorecards and chart."""
from argparse import ArgumentParser
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import pandas as pd

ROOT = Path(__file__).resolve().parent
KEYS = ["iso3", "country", "year"]
SEX = ("female", "male")


def load_snapshot(path, sources):
    df = pd.read_csv(path, dtype={"iso3": "string", "country": "string",
                                  "sex": "string", "source_id": "string"})
    exact = {*KEYS, "sex", "completion_rate_pct", "source_id"}
    if set(df.columns) != exact or df.empty or df.isna().any().any():
        raise ValueError("Missing fields or empty snapshot")
    if df.duplicated(["iso3", "year", "sex"]).any():
        raise ValueError("Duplicate country-year-sex row")
    if not df["sex"].isin(SEX).all() or not df["year"].between(2000, 2100).all():
        raise ValueError("Unknown sex category or invalid year")
    rates = df["completion_rate_pct"]
    if not ((rates >= 0) & (rates < float("inf"))).all():
        raise ValueError("Invalid completion rate")
    if df.groupby("iso3")["country"].nunique().gt(1).any():
        raise ValueError("Inconsistent names for a country")
    if not df["source_id"].isin(sources["source_id"]).all():
        raise ValueError("Missing source citation")
    return df


def scorecard(df):
    wide = df.pivot(index=KEYS, columns="sex", values="completion_rate_pct")
    wide = wide.reindex(columns=list(SEX)).dropna()
    wide.columns.name = None
    wide = wide.rename(columns={s: f"{s}_pct" for s in SEX}).reset_index()
    wide["female_minus_male_pp"] = (wide["female_pct"] - wide["male_pct"]).round(1)
    return wide


def compare_year(wide, year):
    return (wide.loc[wide["year"].eq(year)]
            .sort_values(["female_minus_male_pp", "country"], ascending=[False, True]))


def build_chart(compare, output_path, year):
    colors = ["#087f8c" if x >= 0 else "#bc572f" for x in compare["female_minus_male_pp"]]
    plt.style.use("seaborn-v0_8-whitegrid")
    fig, ax = plt.subplots(figsize=(9, 4))
    fig.patch.set_facecolor("#f4f8fa")
    ax.set_facecolor("#f4f8fa")
    bars = ax.barh(compare["country"], compare["female_minus_male_pp"], color=colors, height=.48)
    ax.invert_yaxis()
    ax.axvline(0, color="#25334c", linewidth=1)
    ax.bar_label(bars, labels=[f"{v:+.1f} pp" for v in compare["female_minus_male_pp"]],
                 padding=5, fontsize=11)
    ax.set_xlim(min(-4.8, compare["female_minus_male_pp"].min() - 3),
                max(25, compare["female_minus_male_pp"].max() + 4))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:g}"))
    ax.set_xlabel("Female rate minus male rate (percentage points)", labelpad=10)
    ax.set_title(f"Lower-secondary completion | {year}", loc="left",
                 fontsize=17, weight="bold", pad=16)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.yaxis.grid(False)
    fig.text(.125, .025, "Sources: UNESCO Institute for Statistics, via World Bank. Same-year pairs only.",
             fontsize=8.8, color="#455669")
    fig.tight_layout(rect=[.02, .06, .98, 1])
    fig.savefig(output_path, dpi=170, facecolor=fig.get_facecolor())
    plt.close(fig)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, default=2024)
    parser.add_argument("--input", type=Path, default=ROOT / "data/completion_snapshot.csv")
    parser.add_argument("--output", type=Path, default=ROOT / "output")
    args = parser.parse_args()
    sources = pd.read_csv(ROOT / "data/sources.csv")
    df = load_snapshot(args.input, sources)
    score = scorecard(df)
    same = compare_year(score, args.year)
    if same.empty:
        parser.error("No female–male pairs for the requested year")
    args.output.mkdir(parents=True, exist_ok=True)
    score.sort_values(KEYS).to_csv(args.output / "all_available_pairs.csv", index=False)
    same.to_csv(args.output / f"comparison_{args.year}.csv", index=False)
    completeness = (pd.crosstab(index=df["country"], columns=df["year"])
                    .eq(len(SEX)).rename_axis(index="country"))
    completeness.to_csv(args.output / "pair_coverage.csv")
    build_chart(same, args.output / f"completion_gap_{args.year}.png", args.year)
    print(same.to_string(index=False))


if __name__ == "__main__":
    main()
