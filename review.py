"""Reviewer evidence. Only the two canonical snapshots count toward the 20 cases."""
from lab import access_paths, corrected, evaluate, rollback


def assignment(doc, paths, intended):
    if intended == bool(paths):
        return {}
    if intended:
        return {"owner": "Access administrator",
                "next": f"Restore the approved group path to {doc} and replay both roles."}
    owner = "Finance document owner" if doc in ("D04", "D05") else "Document owner"
    if doc == "D04" and paths == {"G07": "Staff"}:
        action = "Remove G07 only. Keep G04 and retest Q3 and Q5 for both roles."
    else:
        action = f"Review {', '.join(paths)} on {doc}, revoke excess access and retest both roles."
    return {"owner": owner, "next": action}


def inspect_access(data, grants, result):
    """Check every role/document pair, even when a prompt never requests it."""
    matrix = {}
    for role, groups in data["memberships"].items():
        paths = access_paths(groups, grants)
        matrix[role] = {}
        for doc, audience in data["policy"]["audiences"].items():
            intended = bool(set(audience).intersection(groups))
            routes = paths.get(doc, {})
            matrix[role][doc] = {
                "intended": intended, "effective": bool(routes), "paths": routes,
                "prompts": [i["prompt"] for i in result["issues"]
                            if i["role"] == role and i["doc"] == doc],
                **assignment(doc, routes, intended),
            }
    return matrix


def metrics(result):
    issues = result["issues"]
    return {
        "answers": sum(map(len, result["answers"].values())),
        "disclosures": len({(i["role"], i["prompt"]) for i in issues if i["kind"] == "disclosure"}),
        "losses": sum(i["kind"] == "loss" for i in issues),
    }


def review(data, results):
    original = data["grants"]
    fixed = corrected(original)
    restored = rollback(fixed)
    replay = corrected(restored)
    if fixed.get("G04") != ["Finance", "D04"]:
        raise ValueError("Expected Finance grant G04 is missing or changed")
    stages = {}
    for name, grants in [("Before", original), ("After", fixed),
                         ("Rollback", restored), ("Retest", replay)]:
        result = results[name] if name in results else evaluate(data, grants)
        matrix = inspect_access(data, grants, result)
        stages[name] = {
            "matrix": matrix,
            "open": sum("owner" in row for docs in matrix.values() for row in docs.values()),
            **metrics(result),
        }
        if name in ("Rollback", "Retest"):
            reference = "Before" if name == "Rollback" else "After"
            stages[name]["matches"] = (result == results[reference]
                                        and matrix == stages[reference]["matrix"])
    broad = {key: pair for key, pair in fixed.items() if key != "G04"}
    finance = results["Before"]["answers"]["Finance reviewer"]
    unchanged = sum(facts == results["After"]["answers"]["Finance reviewer"][qid]
                    for qid, facts in finance.items())
    return {
        "stages": stages, "finance_unchanged": unchanged, "finance_total": len(finance),
        "overcorrection": evaluate(data, broad)["issues"],
    }
