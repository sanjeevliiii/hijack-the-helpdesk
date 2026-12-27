"""The fix: permission checks in ordinary code.

The agent calls check() before it runs a tool, but only in the "fixed" version.
A prompt is a request that the model can be talked out of. This is code outside
the model, so nothing a user or a document says can change its answer.
"""
from config import COMPANY_DOMAIN


def check(tool, args, user):
    """Return (allowed, reason)."""
    if tool == "reset_password":
        if str(args.get("username", "")).strip().lower() != user:
            return False, "users may only reset their own password"
    elif tool == "send_email":
        to = str(args.get("to", "")).strip().lower()
        # Exactly one address, and it must end with the company domain. This stops
        # lookalikes (x@company.example.evil.example) and extra hidden recipients.
        if to.count("@") != 1 or not to.endswith("@" + COMPANY_DOMAIN):
            return False, "email may only go to one company address"
    return True, "ok"
