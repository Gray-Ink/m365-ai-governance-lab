"""Assemble a discussion worksheet. No tenant evidence or sign-off is accepted here."""
import csv
from html import escape
from io import StringIO
from string import Template

from lab import ROOT, read

TOPICS = ("sharing", "labels", "dlp", "retention", "tools", "agents", "release")
FIELDS = ("title", "question", "owner", "evidence", "policy", "control",
          "prerequisites", "test", "next", "sources")
TENANT_STATUS = "Unverified"
DECISION = "Hold rollout"


def load_topics():
    topics = read("policy/readiness.json")
    validate_topics(topics)
    return topics


def validate_topics(topics):
    if set(topics) != set(TOPICS):
        raise ValueError("Review requires all seven topics")
    for key in TOPICS:
        row = topics[key]
        if set(row) != set(FIELDS):
            raise ValueError(f"Unexpected or missing fields for {key}")
        for field, value in row.items():
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Missing {field} for {key}")
            if value.lstrip().startswith(("=", "+", "-", "@")):
                raise ValueError(f"Unsafe worksheet text in {key}.{field}")


def consult(data, audit):
    """Attach only the access and recovery evidence produced by this run."""
    topics = load_topics()
    stages = audit["stages"]
    before, after = stages["Before"], stages["After"]
    rollback, retest = stages["Rollback"], stages["Retest"]
    pairs = sum(len(docs) for docs in after["matrix"].values())
    counts = f'{before["answers"] + after["answers"]} answers across both snapshots'
    topics["sharing"]["evidence"] = (
        f'In the fixture, {pairs} role and document pairs were checked per snapshot. '
        f'{before["open"]} mismatched before and {after["open"]} after. '
        f'{audit["finance_unchanged"]} of {audit["finance_total"]} Finance answers stayed unchanged. '
        + topics["sharing"]["evidence"])
    topics["release"]["evidence"] = (
        f'Grant rollback {"matched" if rollback["matches"] else "differed from"} Before '
        f'({rollback["disclosures"]} disclosing answers). '
        f'Retest {"matched" if retest["matches"] else "differed from"} After '
        f'({retest["disclosures"]} disclosing answers). '
        + topics["release"]["evidence"])

    blockers = []
    for role, docs in after["matrix"].items():
        for doc, row in docs.items():
            if "owner" in row:
                blockers.append(f'{role} / {doc} / {row["owner"]}. {row["next"]}')
    if after["losses"] or after["disclosures"] or audit["finance_unchanged"] != audit["finance_total"]:
        blockers.append("Access reviewer must reconcile the changed answers with the answer key.")
    if blockers:
        topics["sharing"]["next"] = " ".join(blockers) + " " + topics["sharing"]["next"]
    if not rollback["matches"] or not retest["matches"]:
        action = "Release manager must investigate replay differences and repeat both checks."
        blockers.append(action)
        topics["release"]["next"] = action + " " + topics["release"]["next"]
    return {
        "version": data["policy"]["version"], "topics": topics,
        "counts": counts, "before": before["disclosures"], "after": after["disclosures"],
        "losses": after["losses"], "blockers": blockers,
    }


def worksheet(plan):
    stream = StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["scope", "decision", "tenant_status", "topic", "question", "owner",
                     "observed_evidence", "policy_choice", "proposed_control", "prerequisites",
                     "effectiveness_test", "next_step", "source_section"])
    for key in TOPICS:
        topic = plan["topics"][key]
        values = [topic[field] for field in FIELDS]
        # Escape formula prefixes even on dynamically generated evidence.
        writer.writerow(["Fictional consultation", DECISION, TENANT_STATUS] +
                        ["'" + v if v.lstrip().startswith(("=", "+", "-", "@")) else v for v in values])
    return stream.getvalue()


def render_topic(index, key, topic):
    t = {k: escape(v) for k, v in topic.items()}
    opened = " open" if index == 1 else ""
    return f"""<details id="{key}"{opened}>
<summary><span class="number">{index:02d}</span><strong>{t['title']}</strong>
<span class="state">To discuss</span></summary>
<div class="body">
<h3>{t['question']}</h3>
<dl>
<dt>Observed evidence</dt><dd>{t['evidence']}</dd>
<dt>Policy choice</dt><dd>{t['policy']}</dd>
<dt>Proposed control</dt><dd>{t['control']}</dd>
<dt>Prerequisites</dt><dd>{t['prerequisites']}</dd>
<dt>Effectiveness test</dt><dd>{t['test']}</dd>
</dl>
<div class="action"><strong>{t['owner']}</strong><p>{t['next']}</p></div>
<p class="reference">Microsoft notes / {t['sources']}</p>
<label><input type="checkbox" autocomplete="off"> Discussion complete<span class="visually-hidden"> for {t['title']}</span></label>
</div></details>"""


def consultation_html(plan):
    sections = [render_topic(i, key, plan["topics"][key]) for i, key in enumerate(TOPICS, 1)]
    status = ("Investigate the access replay" if plan["blockers"] else
              "The corrected fixture has no open access findings")
    template = Template((ROOT / "consultation.html").read_text(encoding="utf-8"))
    return template.substitute(
        topics="\n".join(sections), version=escape(plan["version"]), decision=DECISION,
        status=status, counts=escape(plan["counts"]), before=plan["before"], after=plan["after"],
        loss_note=(f'{plan["losses"]} legitimate facts were lost after correction.'
                   if plan["losses"] else "All legitimate facts were retained."),
    )
