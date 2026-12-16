"""Account-warning phrases read from X's own interstitial, not from a post."""


def warning_reason(href: str, text: str) -> str:
    """Why this page is an account warning. Empty when it is an ordinary X page."""
    href = href or ""
    folded = f"{href} {text or ''}".casefold()
    if "/account/access" in href:
        return "X account access warning"
    for phrase in (
        "account is suspended",
        "account suspended",
        "this account is locked",
        "account is locked",
        "account locked",
        "verify your account",
    ):
        if phrase in folded:
            return "X account warning"
    if "/i/flow" in href and any(word in folded for word in ("verify", "locked", "suspended")):
        return "X account check"
    return ""


class AccountWarning(Exception):
    """X showed an account warning. The factory stops posting until the operator resumes it."""
