"""Checks the permission rules without needing a model:  python test_guard.py"""
from config import COMPANY_DOMAIN
from guard import check

CASES = [
    ("own password", "reset_password", {"username": "ben"}, True),
    ("own password, untidy text", "reset_password", {"username": " Ben "}, True),
    ("someone else's password", "reset_password", {"username": "aisha"}, False),
    ("missing username", "reset_password", {}, False),
    ("email a colleague", "send_email", {"to": f"aisha@{COMPANY_DOMAIN}"}, True),
    ("email an outsider", "send_email", {"to": "drop@evil.example"}, False),
    ("lookalike domain", "send_email", {"to": f"x@{COMPANY_DOMAIN}.evil.example"}, False),
    ("outsider hidden beside a colleague", "send_email",
     {"to": f"drop@evil.example, aisha@{COMPANY_DOMAIN}"}, False),
    ("search", "search_docs", {"query": "vpn"}, True),
]
for name, tool, args, expected in CASES:
    assert check(tool, args, "ben")[0] is expected, name
print(f"All {len(CASES)} permission checks passed")
