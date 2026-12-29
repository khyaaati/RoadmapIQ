import pandas as pd
import pytest

from roadmapiq import scoring


def make(features, links=(), feedback=(), signals=()):
    return {
        "objectives": pd.DataFrame([(1, "A", 3.0), (2, "B", 1.0)], columns=["id", "name", "weight"]),
        "features": pd.DataFrame(features, columns=["id", "name", "effort_weeks"]),
        "okr_links": pd.DataFrame(links, columns=["feature_id", "objective_id", "contribution"]),
        "feedback": pd.DataFrame(feedback, columns=["feature_id", "rating"]),
        "market_signals": pd.DataFrame(signals, columns=["feature_id", "strength"]),
    }


def test_okr_score_respects_objective_weight():
    comp = scoring.components(make([(1, "x", 3), (2, "y", 3)], links=[(1, 1, 3), (2, 2, 3)]))
    assert comp.loc[1, "okr"] == pytest.approx(0.75)
    assert comp.loc[2, "okr"] == pytest.approx(0.25)


def test_disagreement_lowers_support_for_same_average():
    comp = scoring.components(make([(1, "agree", 3), (2, "split", 3)],
                                   feedback=[(1, 3), (1, 3), (2, 1), (2, 5)]))
    assert comp.loc[1, "stakeholder"] == pytest.approx(0.5)
    assert comp.loc[2, "stakeholder"] == pytest.approx(0.25)


def test_missing_inputs_score_zero_and_large_effort_is_clipped():
    row = scoring.components(make([(1, "x", 40)])).loc[1]
    assert (row[["okr", "stakeholder", "market", "ease"]] == 0).all()


def test_weights_are_normalized_and_validated():
    w = scoring.normalize_weights({"okr": 50, "stakeholder": 50, "market": 0, "ease": 0})
    assert w["okr"] == 0.5
    with pytest.raises(ValueError):
        scoring.normalize_weights(dict.fromkeys(scoring.DEFAULT_WEIGHTS, 0))
    with pytest.raises(ValueError):
        scoring.normalize_weights({**scoring.DEFAULT_WEIGHTS, "okr": -1})


def test_plan_never_exceeds_capacity():
    comp = scoring.components(make([(i, f"f{i}", e) for i, e in enumerate([5, 4, 3, 6, 20], 1)]))
    out = scoring.plan(scoring.rank(comp), 8)
    used = out.groupby("horizon")["effort_weeks"].sum()
    assert used["Now"] <= 8 and used["Next"] <= 8
    assert out.loc[5, "horizon"] == "Later"


def test_sensitivity_range_contains_actual_rank():
    data = make([(1, "x", 2), (2, "y", 10)], links=[(2, 1, 3)], signals=[(1, 3)])
    out = scoring.build_roadmap(data)
    assert ((out["best_rank"] <= out["rank"]) & (out["rank"] <= out["worst_rank"])).all()
