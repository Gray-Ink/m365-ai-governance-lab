import csv
from io import StringIO

import pytest

from consultation import consult, consultation_html, load_topics, validate_topics, worksheet
from lab import ROOT, load, simulate
from review import review


@pytest.fixture
def plan():
    data = load()
    return consult(data, review(data, simulate(data)))


def test_seven_distinct_decisions_and_references(plan):
    assert list(plan["topics"]) == [
        "sharing", "labels", "dlp", "retention", "tools", "agents", "release"]
    notes = (ROOT / "docs/microsoft-notes.md").read_text(encoding="utf-8")
    assert len({topic["title"] for topic in plan["topics"].values()}) == 7
    for topic in plan["topics"].values():
        assert f'## {topic["sources"]}\n' in notes
        assert all(topic[field].strip() for field in (
            "evidence", "policy", "control", "prerequisites", "test", "owner", "next"))


@pytest.mark.parametrize("field", ["evidence", "policy", "control", "prerequisites", "test", "owner", "next"])
def test_blank_decision_fields_are_rejected(field):
    topics = load_topics()
    topics["tools"][field] = "  "
    with pytest.raises(ValueError, match=field):
        validate_topics(topics)


def test_unknown_or_missing_topic_rejected():
    topics = load_topics()
    topics["unknown"] = topics.pop("sharing")
    with pytest.raises(ValueError, match="seven topics"):
        validate_topics(topics)


def test_no_claim_of_tenant_approval(plan):
    rows = list(csv.DictReader(StringIO(worksheet(plan))))
    html = consultation_html(plan)
    assert len(rows) == 7
    assert plan["blockers"] == []
    assert "Hold rollout" in html and "20 answers across both snapshots" in html
    assert "1 mismatched before and 0 after" in rows[0]["observed_evidence"]
    assert "5 of 5 Finance answers" in rows[0]["observed_evidence"]
    assert "Grant rollback matched Before" in rows[-1]["observed_evidence"]
    assert "Retest matched After" in rows[-1]["observed_evidence"]
    for row, topic in zip(rows, plan["topics"].values(), strict=True):
        assert row["scope"] == "Fictional consultation"
        assert row["decision"] == "Hold rollout" and row["tenant_status"] == "Unverified"
        assert row["topic"] == topic["title"] and row["owner"] == topic["owner"]
        assert row["effectiveness_test"] == topic["test"]
        assert row["next_step"] == topic["next"]
        assert row["question"] in html


def test_unprompted_exposure_escalates_even_when_answers_look_clean():
    data = load()
    del data["prompts"]["Q4"]
    data["grants"]["G08"] = ["Staff", "D05"]
    plan = consult(data, review(data, simulate(data)))
    assert plan["after"] == 0 and plan["blockers"]
    assert "G08" in plan["topics"]["sharing"]["next"]
    assert "Investigate the access replay" in consultation_html(plan)
    assert "16 answers across both snapshots" in consultation_html(plan)


def test_mismatch_updates_correct_owner_and_evidence():
    data = load()
    data["grants"]["G08"] = ["Staff", "D05"]
    audit = review(data, simulate(data))
    audit["stages"]["Retest"]["matches"] = False
    plan = consult(data, audit)
    assert (plan["before"], plan["after"]) == (3, 1)
    assert "D05" in plan["topics"]["sharing"]["next"]
    assert "investigate replay" in plan["topics"]["release"]["next"]
    assert "Retest differed from" in plan["topics"]["release"]["evidence"]
    assert "Hold rollout" in consultation_html(plan)


def test_loss_detected_and_referred():
    data = load()
    del data["grants"]["G06"]
    plan = consult(data, review(data, simulate(data)))
    assert plan["losses"] == 2
    assert "Access administrator" in plan["topics"]["sharing"]["next"]
    assert "All legitimate facts were retained" not in consultation_html(plan)


def test_offline_links_and_escaping(plan):
    plan["version"] = "<script>fail()</script>"
    plan["topics"]["agents"]["owner"] = "<img src=example>"
    html = consultation_html(plan)
    assert plan["version"] not in html and "<img" not in html
    assert "http:" not in html and "https:" not in html
    assert "localStorage" not in html and "fetch(" not in html
    for path in ("report.html", "readiness.csv", "executive-summary.html", "before-after.csv"):
        assert f'href="{path}"' in html


def test_worksheet_formula_prefix_rejected():
    topics = load_topics()
    topics["agents"]["owner"] = "  =1+1"
    with pytest.raises(ValueError, match="Unsafe"):
        validate_topics(topics)
