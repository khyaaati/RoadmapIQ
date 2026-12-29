"""Scoring engine. Pure functions over DataFrames, with no web or database code.

Every component is on a 0-1 scale, so weights can be compared directly.
"""
import pandas as pd

DEFAULT_WEIGHTS = {"okr": 0.40, "stakeholder": 0.25, "market": 0.15, "ease": 0.20}
LABELS = {
    "okr": "OKR alignment",
    "stakeholder": "stakeholder support",
    "market": "market signal",
    "ease": "ease of delivery",
}
MAX_EFFORT_WEEKS = 12  # features this large or larger get an ease score of 0
MAX_CONTRIBUTION = 3


def normalize_weights(weights):
    if any(weights[k] < 0 for k in DEFAULT_WEIGHTS):
        raise ValueError("Weights cannot be negative.")
    total = sum(weights[k] for k in DEFAULT_WEIGHTS)
    if total <= 0:
        raise ValueError("At least one weight must be above zero.")
    return {k: weights[k] / total for k in DEFAULT_WEIGHTS}


def components(data):
    """One row per feature with its four 0-1 component scores."""
    out = data["features"].set_index("id")

    links = data["okr_links"].merge(data["objectives"], left_on="objective_id", right_on="id")
    possible = MAX_CONTRIBUTION * data["objectives"]["weight"].sum()
    earned = (links["contribution"] * links["weight"]).groupby(links["feature_id"]).sum()
    out["okr"] = earned / possible if possible else 0.0

    # Support is the average rating, discounted when teams disagree.
    # 2 is the largest standard deviation possible on a 1-5 scale.
    ratings = data["feedback"].groupby("feature_id")["rating"]
    out["disagreement"] = ratings.std(ddof=0) / 2
    out["stakeholder"] = (ratings.mean() - 1) / 4 * (1 - 0.5 * out["disagreement"])

    out["market"] = data["market_signals"].groupby("feature_id")["strength"].mean() / 5
    out["ease"] = (1 - out["effort_weeks"] / MAX_EFFORT_WEEKS).clip(lower=0)

    numeric = ["okr", "stakeholder", "market", "ease", "disagreement"]
    out[numeric] = out[numeric].astype(float).fillna(0.0)
    return out


def rank(comp, weights=None):
    """Add a 0-100 score and a rank, best first. Ties break by name."""
    w = normalize_weights(weights or DEFAULT_WEIGHTS)
    out = comp.copy()
    out["score"] = sum(out[k] * w[k] for k in w) * 100
    out = out.sort_values(["score", "name"], ascending=[False, True])
    out["rank"] = range(1, len(out) + 1)
    return out


def sensitivity(comp, weights=None, shift=0.5):
    """Best and worst rank when each weight in turn moves up or down by `shift`."""
    base = normalize_weights(weights or DEFAULT_WEIGHTS)
    runs = [rank(comp, base)["rank"]]
    for key in base:
        for factor in (1 - shift, 1 + shift):
            varied = {**base, key: base[key] * factor}
            if sum(varied.values()) > 0:
                runs.append(rank(comp, varied)["rank"])
    ranks = pd.concat(runs, axis=1)
    return pd.DataFrame({"best_rank": ranks.min(axis=1), "worst_rank": ranks.max(axis=1)})


def plan(ranked, capacity_weeks):
    """Fill Now, then Next, in rank order within capacity. The rest is Later.

    A small, lower-ranked feature can use capacity that a larger one cannot fit.
    """
    left = {"Now": capacity_weeks, "Next": capacity_weeks}
    horizons = []
    for effort in ranked["effort_weeks"]:
        slot = next((h for h in left if effort <= left[h]), "Later")
        if slot != "Later":
            left[slot] -= effort
        horizons.append(slot)
    return ranked.assign(horizon=horizons)


def explain(row, weights=None):
    """A plain-language reason for a feature's position."""
    w = normalize_weights(weights or DEFAULT_WEIGHTS)
    parts = sorted(w, key=lambda k: row[k] * w[k], reverse=True)
    text = f"Driven mostly by {LABELS[parts[0]]} and {LABELS[parts[1]]}."
    weakest = min(parts[2:], key=lambda k: row[k])
    text += f" Weakest on {LABELS[weakest]}."
    if row["disagreement"] >= 0.5:
        text += " Teams disagree on this one, so align before committing."
    if row["worst_rank"] - row["best_rank"] >= 3:
        text += " Its rank depends heavily on the weights."
    return text


def build_roadmap(data, weights=None, capacity_weeks=12):
    comp = components(data)
    out = plan(rank(comp, weights), capacity_weeks).join(sensitivity(comp, weights))
    out["why"] = [explain(row, weights) for _, row in out.iterrows()]
    return out
