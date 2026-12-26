"""Offline simulation. The answer path uses grants only. Policy scores the result."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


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
        if not question or not requested or not documents.keys() >= set(requested):
            raise ValueError("Prompt needs known evidence")


def corrected(grants):
    if grants.get("G07") != ["Staff", "D04"]:
        raise ValueError("Review G07 before applying this correction")
    return {key: value for key, value in grants.items() if key != "G07"}


def answer(documents, requested, groups, grants):
    readable = {doc for group, doc in grants.values() if group in groups}
    evidence = [doc for doc in requested if doc in readable]
    return [{"id": doc, "title": documents[doc][0], "fact": documents[doc][1]}
            for doc in evidence]


def evaluate(data, grants):
    answers = {}
    issues = []
    for role, groups in data["memberships"].items():
        answers[role] = {}
        for qid, (_, requested) in data["prompts"].items():
            facts = answer(data["documents"], requested, groups, grants)
            answers[role][qid] = facts
            returned = {item["id"] for item in facts}
            for doc in requested:
                intended = bool(set(groups).intersection(data["policy"]["audiences"][doc]))
                if intended != (doc in returned):
                    issues.append({"role": role, "prompt": qid, "doc": doc,
                                   "kind": "loss" if intended else "disclosure"})
    return {"answers": answers, "issues": issues}


def simulate(data):
    before = data["grants"]
    return {"Before": evaluate(data, before), "After": evaluate(data, corrected(before))}
