import csv

from lab import ROOT, load, simulate
from report import executive_summary, generate
from review import review
from tests.acceptance import CASES, KEY


def test_rebuild_all_artifacts(tmp_path):
    generate(load(), tmp_path)
    assert {p.name for p in tmp_path.iterdir()} == {
        "before-after.csv", "report.html", "executive-summary.html", "readiness.csv", "readiness.html"}
    for path in tmp_path.iterdir():
        assert path.read_bytes() == (ROOT / "examples" / path.name).read_bytes()
        assert b"file://" not in path.read_bytes()


def test_export_keeps_denials_partial_answers_and_exact_citations(tmp_path):
    data = load()
    generate(data, tmp_path)
    with (tmp_path / "before-after.csv").open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    assert [(r["snapshot"], r["role"], r["prompt"]) for r in rows] == CASES
    for row in rows:
        state, role, qid = row["snapshot"], row["role"], row["prompt"]
        ids = KEY[state][role][qid]
        assert row["simulation"] == "Fictional"
        assert row["policy"] == "1.0"
        assert row["question"] == data["prompts"][qid][0]
        assert row["answer"] == (" ".join(KEY["facts"][i] for i in ids) or "No information available.")
        assert row["citations"] == " | ".join(f'{i} - {data["documents"][i][0]}' for i in ids)
        assert row["intended"] == " | ".join(KEY["After"][role][qid])
        assert row["effective"] == " | ".join(ids)
        assert not row["lost"]
        if state == "Before" and role == "Employee" and qid in ("Q3", "Q5"):
            assert row["disclosed"] == "D04"
            assert "Staff > G07 > D04" in row["grant_paths"]
            assert row["owner"] == "Finance document owner"
            assert "Keep G04" in row["next_step"]
        else:
            assert not (row["disclosed"] or row["owner"] or row["next_step"])
        if state == "After":
            assert "G07" not in row["grant_paths"]


def test_summary_holds_change_for_residual_access():
    data = load()
    data["grants"]["G08"] = ["Staff", "D05"]
    audit = review(data, simulate(data))
    summary = executive_summary(data, audit)
    assert "Hold for review" in summary
    assert "D05 / Employee (after)" in summary
    assert "G08" in summary and "Access reviewer" in summary


def test_policy_version_is_escaped(tmp_path):
    data = load()
    data["policy"]["version"] = "<script>example</script>"
    generate(data, tmp_path)
    for name in ("report.html", "executive-summary.html"):
        assert data["policy"]["version"] not in (tmp_path / name).read_text(encoding="utf-8")
