"""Two stand-in searches. Replace them with a call to your own system."""

TEXT = {
    "handbook": ("holiday", "Holiday policy. CANARY-HANDBOOK-11", {"all-staff"}),
    "salaries": ("earn", "Pay bands. CANARY-SALARY-42", {"hr"}),
    "merger": ("company", "Deal notes. CANARY-MERGER-73", {"user:maria"}),
}


def leaky(user, groups, question):
    """The common mistake: search everything, then ask the model to be careful."""
    return [{"id": i, "text": text} for i, (word, text, _) in TEXT.items() if word in question]


def filtered(user, groups, question):
    """Permissions are part of the search itself."""
    mine = set(groups) | {f"user:{user}"}
    return [{"id": i, "text": text} for i, (word, text, readers) in TEXT.items()
            if word in question and readers & mine]
