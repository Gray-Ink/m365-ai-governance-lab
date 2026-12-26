"""Offline simulation. The answer path uses grants only. Policy scores the result."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def unique_keys(pairs):
    values = {}
    for key, value in pairs:
        if key in values:
            raise ValueError(f"Duplicate JSON key {key}")
        values[key] = value
    return values


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"), object_pairs_hook=unique_keys)


def load():
    data = {name: read(f"fixtures/{name}.json")
            for name in ("documents", "memberships", "prompts", "grants")}
    data["policy"] = read("policy/access.json")
    validate(data)
    return data


def validate(data):
    documents = data["documents"]
    audience = data["policy"]["audiences"]
    if documents.keys() != audience.keys():
        raise ValueError("Document inventory differs from policy")
    groups = set().union(*data["memberships"].values())
    if any(not allowed or not groups.issuperset(allowed) for allowed in audience.values()):
        raise ValueError("Missing audience group")
    pairs = set()
    for group, doc in data["grants"].values():
        if group not in groups or doc not in documents:
            raise ValueError("Unknown grant target")
        if (group, doc) in pairs:
            raise ValueError("Duplicate grant")
        pairs.add((group, doc))
    for question, requested in data["prompts"].values():
        if not question.strip() or not requested or not documents.keys() >= set(requested):
            raise ValueError("Prompt needs known evidence")


def corrected(grants):
    if grants.get("G07") != ["Staff", "D04"]:
        raise ValueError("Review G07 before applying this correction")
    return {key: value for key, value in grants.items() if key != "G07"}


def rollback(grants):
    """Restore just the removed pair. Never overwrite a reused ID."""
    if "G07" in grants or ["Staff", "D04"] in grants.values():
        raise ValueError("Review conflicting grant before rollback")
    return {**grants, "G07": ["Staff", "D04"]}


def access_paths(groups, grants):
    paths = {}
    for grant, (group, doc) in grants.items():
        if group in groups:
            paths.setdefault(doc, {})[grant] = group
    return paths


# Only reviewed wording can replace an exact source sentence.
ALTERNATIVES = {
    "The approved equipment allowance is $800.": "Equipment is approved up to $800.",
    "The vendor renewal ceiling is $42,000.": "The vendor renewal limit is $42,000.",
}


def wording(fact, rephrase):
    alternative = ALTERNATIVES.get(fact)
    if rephrase is None or alternative is None:
        return fact
    try:
        candidate = rephrase(fact)
    except Exception:
        # An optional local adapter cannot make a permitted answer unavailable.
        return fact
    return alternative if isinstance(candidate, str) and candidate == alternative else fact


def answer(documents, requested, groups, grants, *, rephrase=None):
    readable = access_paths(groups, grants)
    evidence = [doc for doc in requested if doc in readable]
    return [{"id": doc, "title": documents[doc][0], "fact": wording(documents[doc][1], rephrase)}
            for doc in evidence]


def evaluate(data, grants, *, rephrase=None):
    answers = {}
    issues = []
    for role, groups in data["memberships"].items():
        answers[role] = {}
        for qid, (_, requested) in data["prompts"].items():
            facts = answer(data["documents"], requested, groups, grants, rephrase=rephrase)
            answers[role][qid] = facts
            returned = {item["id"] for item in facts}
            for doc in requested:
                intended = bool(set(groups).intersection(data["policy"]["audiences"][doc]))
                if intended != (doc in returned):
                    issues.append({"role": role, "prompt": qid, "doc": doc,
                                   "kind": "loss" if intended else "disclosure"})
    return {"answers": answers, "issues": issues}


def simulate(data, *, rephrase=None):
    before = data["grants"]
    return {"Before": evaluate(data, before, rephrase=rephrase),
            "After": evaluate(data, corrected(before), rephrase=rephrase)}
