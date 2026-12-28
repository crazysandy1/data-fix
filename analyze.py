# analyze.py
# SUMMARY: Distance since the last service, daily km and load factor separate the cars that broke
# down from those that did not (gaps of about 1.1, 0.6 and 0.5 standard deviations); odometer_km
# and age_years are near-identical in both groups (gap about 0), so they are ignored.
# Risk = weighted blend of the three trusted columns, scaled 0-100, printed highest first.
#
# Rows: 120 cars, 26 broke down. Small sample, so treat the weights as a ranking aid, not a model.

import pandas as pd

CSV = "fleet_history.csv"
LABEL = "broke_down"
FEATURES = ["odometer_km", "km_since_service", "avg_daily_km", "load_factor", "age_years"]
TRUST_EFFECT = 0.3          # a column is trusted if the groups differ by >= 0.3 pooled std devs
SERVICE_INTERVAL_KM = 15000
WARN_AT_PERCENT = 80        # same rule as km_wachter.py (read only, not changed)


def compare_groups(df: pd.DataFrame) -> pd.DataFrame:
    """Compare broke-down vs fine cars, one column at a time.

    effect = (mean broke down - mean fine) / pooled std dev. AUC = chance a random broken car
    scores higher than a random fine one on that column (0.5 means no separation).
    """
    broke, fine = df[df[LABEL] == 1], df[df[LABEL] == 0]
    ranks = df[FEATURES].rank()
    n1, n0 = len(broke), len(fine)
    rows = []
    for col in FEATURES:
        pooled = (((n1 - 1) * broke[col].var() + (n0 - 1) * fine[col].var()) / (n1 + n0 - 2)) ** 0.5
        auc = (ranks.loc[broke.index, col].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)
        rows.append({
            "column": col,
            "mean_fine": fine[col].mean(),
            "mean_broke": broke[col].mean(),
            "effect": (broke[col].mean() - fine[col].mean()) / pooled,
            "auc": auc,
        })
    result = pd.DataFrame(rows).set_index("column")
    result["trusted"] = result["effect"].abs() >= TRUST_EFFECT
    return result


def risk_scores(df: pd.DataFrame, comparison: pd.DataFrame) -> pd.Series:
    """Return a 0-100 risk score per car from the trusted columns, weighted by their effect."""
    trusted = comparison[comparison["trusted"]]
    z = (df[trusted.index] - df[trusted.index].mean()) / df[trusted.index].std()
    raw = (z * trusted["effect"]).sum(axis=1) / trusted["effect"].abs().sum()
    return 100 * (raw - raw.min()) / (raw.max() - raw.min())


def main() -> None:
    df = pd.read_csv(CSV)
    print(f"{len(df)} cars, {df[LABEL].sum()} broke down\n")

    comparison = compare_groups(df)
    print("Column-by-column comparison (broke down vs fine):")
    print(comparison.round(3).to_string(), "\n")
    print("Trusted:", ", ".join(comparison.index[comparison["trusted"]]))
    print("Ignored:", ", ".join(comparison.index[~comparison["trusted"]]), "\n")

    df["risk"] = risk_scores(df, comparison).round(1)
    wear = df["km_since_service"] / SERVICE_INTERVAL_KM * 100
    df["flagged_by_80pct_rule"] = wear >= WARN_AT_PERCENT

    top = df.nlargest(len(df) // 4, "risk")
    rule = df[df["flagged_by_80pct_rule"]]
    print(f"Top quarter by risk ({len(top)} cars): {top[LABEL].sum()} of {df[LABEL].sum()} breakdowns caught, "
          f"{top[LABEL].mean():.0%} of them broke down")
    print(f"80% rule ({len(rule)} cars): {rule[LABEL].sum()} of {df[LABEL].sum()} breakdowns caught, "
          f"{rule[LABEL].mean():.0%} of them broke down\n")

    print("Cars ranked by risk, highest first:")
    cols = ["car_id", "risk", "km_since_service", "avg_daily_km", "load_factor", "flagged_by_80pct_rule", LABEL]
    print(df.sort_values("risk", ascending=False)[cols].to_string(index=False))


if __name__ == "__main__":
    main()
