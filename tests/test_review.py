import json

import pytest

from lab import answer, corrected, evaluate, load, rollback, simulate, unique_keys
from review import inspect_access, metrics, review


def test_every_path_and_retest():
    data = load()
    original = data["grants"].copy()
    result = review(data, simulate(data))
    stages = result["stages"]
    assert list(stages) == ["Before", "After", "Rollback", "Retest"]
    assert result["finance_unchanged"] == result["finance_total"] == 5
    assert [s["open"] for s in stages.values()] == [1, 0, 1, 0]
    assert [s["disclosures"] for s in stages.values()] == [2, 0, 2, 0]
    assert stages["Rollback"]["matches"] and stages["Retest"]["matches"]
    for name, stage in stages.items():
        exposed = name in {"Before", "Rollback"}
        matrix = stage["matrix"]
        for role, docs in matrix.items():
            assert set(docs) == set(data["documents"])
            for doc, row in docs.items():
                allowed = role == "Finance reviewer" or doc not in {"D04", "D05"}
                assert row["intended"] == allowed
                assert row["effective"] == (allowed or (doc == "D04" and exposed))
                assert bool(row["paths"]) == row["effective"]
                assert ("owner" in row) == (allowed != row["effective"])
        staff = matrix["Employee"]["D04"]
        assert staff["paths"] == ({"G07": "Staff"} if exposed else {})
        assert staff["prompts"] == (["Q3", "Q5"] if exposed else [])
        assert matrix["Finance reviewer"]["D04"]["paths"] == {"G04": "Finance", **staff["paths"]}
    assert data["grants"] == original
    assert result["overcorrection"] == [
        {"role": "Finance reviewer", "prompt": q, "doc": "D04", "kind": "loss"}
        for q in ("Q3", "Q5")]


def test_rollback_conflict_and_changed_target():
    data = load()
    with pytest.raises(ValueError, match="conflicting"):
        rollback(data["grants"])
    with pytest.raises(ValueError, match="conflicting"):
        rollback({"G99": ["Staff", "D04"]})
    with pytest.raises(ValueError, match="G07"):
        corrected({"G07": ["Staff", "D05"]})
    del data["grants"]["G04"]
    with pytest.raises(ValueError, match="G04"):
        review(data, simulate(data))


def test_missing_grant_and_unprompted_access_get_owners():
    data = load()
    del data["prompts"]["Q4"]
    grants = corrected(data["grants"])
    grants["G08"] = ["Staff", "D05"]
    del grants["G04"]
    matrix = inspect_access(data, grants, evaluate(data, grants))
    extra = matrix["Employee"]["D05"]
    assert extra["prompts"] == []
    assert extra["owner"] == "Finance document owner" and "G08" in extra["next"]
    missing = matrix["Finance reviewer"]["D04"]
    assert missing["owner"] == "Access administrator" and "Restore" in missing["next"]


def test_rollback_compares_actual_answers():
    data = load()
    results = simulate(data)
    results["Before"]["answers"]["Employee"]["Q5"][0]["fact"] = "Changed"
    assert not review(data, results)["stages"]["Rollback"]["matches"]


def test_multiple_disclosures_in_one_answer_count_once():
    data = load()
    data["prompts"]["Q5"][1].append("D05")
    data["grants"]["G08"] = ["Staff", "D05"]
    result = simulate(data)["Before"]
    assert len(result["issues"]) == 4
    assert metrics(result)["disclosures"] == 3


def test_duplicate_json_identifier_rejected():
    with pytest.raises(ValueError, match="Duplicate JSON key"):
        json.loads('{"G07": ["Staff", "D04"], "G07": ["Staff", "D05"]}', object_pairs_hook=unique_keys)


def test_no_evidence_never_calls_adapter():
    data = load()
    calls = []
    assert answer({}, ["D04"], ["Staff"], corrected(data["grants"]), rephrase=calls.append) == []
    assert calls == []


def test_optional_wording_sees_only_returnable_facts():
    data = load()
    calls = []

    def local(fact):
        calls.append(fact)
        return "Equipment is approved up to $800."

    facts = answer(data["documents"], ["D06", "D04"], ["Staff"], corrected(data["grants"]),
                   rephrase=local)
    assert calls == ["The approved equipment allowance is $800."]
    assert facts == [{"id": "D06", "title": "Equipment guide", "fact": "Equipment is approved up to $800."}]


@pytest.mark.parametrize("candidate", [None, "", "The ceiling is $42,000.", "Approved up to $900.", 42])
def test_unapproved_text_falls_back(candidate):
    data = load()
    assert simulate(data, rephrase=lambda _: candidate) == simulate(data)


def test_adapter_failure_preserves_all_answers_and_citations():
    def unavailable(_):
        raise TimeoutError("Unavailable")

    data = load()
    assert simulate(data, rephrase=unavailable) == simulate(data)
