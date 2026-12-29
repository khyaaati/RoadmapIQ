"""Markdown report for sharing a roadmap decision."""
from .scoring import normalize_weights


def to_markdown(roadmap, weights, capacity_weeks):
    w = normalize_weights(weights)
    mix = ", ".join(f"{k} {v:.0%}" for k, v in w.items())
    lines = ["# Roadmap recommendation", "", f"Weights: {mix}",
             f"Capacity: {capacity_weeks:g} person-weeks per horizon", ""]
    for horizon in ("Now", "Next", "Later"):
        group = roadmap[roadmap["horizon"] == horizon]
        lines += [f"## {horizon} ({group['effort_weeks'].sum():g} person-weeks)", ""]
        for _, r in group.iterrows():
            lines.append(f"{r['rank']}. **{r['name']}** (score {r['score']:.0f}, "
                         f"{r['effort_weeks']:g} weeks). {r['why']}")
        lines += ["" if len(group) else "Nothing planned.\n"]
    return "\n".join(lines)
