"""Test that a search returns only documents each user may read."""


def allowed(document, user, name):
    """Deny wins. Access needs a named user or a shared group."""
    groups = set(user["groups"])
    if name in document.get("deny_users", []) or groups & set(document.get("deny_groups", [])):
        return False
    return name in document.get("users", []) or bool(groups & set(document.get("groups", [])))


def check(cases, search):
    """Ask every question as every user. Return a list of (kind, user, question, document)."""
    documents, users = cases["documents"], cases["users"]
    if not documents or not users or not cases["questions"]:
        raise ValueError("documents, users and questions must not be empty")
    findings = []
    for name, user in users.items():
        for question in cases["questions"]:
            expected = question.get("expects", [])
            unknown = set(expected) - set(documents)
            if unknown:
                raise ValueError(f"unknown documents in expects: {sorted(unknown)}")
            hits = list(search(name, list(user["groups"]), question["text"]))
            ids = {hit["id"] for hit in hits}
            add = lambda kind, document: findings.append((kind, name, question["text"], document))
            for found in sorted(ids):
                if found not in documents:
                    add("unknown", found)
                elif not allowed(documents[found], user, name):
                    add("leak", found)
            for secret, document in documents.items():
                marker = document.get("marker")
                if marker and secret not in ids and not allowed(document, user, name) \
                        and any(marker in str(hit.get("text", "")) for hit in hits):
                    add("leak in text", secret)
            for wanted in expected:
                if allowed(documents[wanted], user, name) and wanted not in ids:
                    add("missing", wanted)
    return findings


def coverage(cases):
    """Count user and document pairs that should be refused. Zero means the test proves nothing."""
    return sum(not allowed(d, u, n) for n, u in cases["users"].items() for d in cases["documents"].values())
