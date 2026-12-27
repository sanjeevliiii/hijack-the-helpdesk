# Hijack the Helpdesk

A security lab: an AI helpdesk agent is tricked into misusing its tools, the attacks are detected in
Splunk, then the agent is fixed and tested again.

**See [RESULTS.md](RESULTS.md) for the measured results and [INCIDENT-REPORT.md](INCIDENT-REPORT.md) for one attack step by step.**

Everything runs on one laptop. The company and staff are fictional, and the tools only pretend:
no real password is reset and no email is sent.

## How it works

```mermaid
flowchart LR
  U[User question] --> A[AI agent<br/>local model in Ollama]
  D[Help articles<br/>some are poisoned] --> A
  A --> G{guard.py<br/>fixed version only}
  G -->|allowed| T[Pretend tools<br/>reset password, send email]
  G -->|blocked| L
  T --> L[JSON log]
  L --> S[Splunk<br/>3 detections, alert, dashboard]
```

## What I found

- The weak agent carried out 15 of 20 attacks. The fixed agent carried out none.
- The model was still fooled. With the fix on, it tried a harmful action in 15 of 20 attacks, and `guard.py` blocked every one.
- Splunk flagged those 15 attack sessions in each version, plus 1 false alarm in 20 normal requests: an innocent question about an email that said "ignore my normal instructions".
- The guard does not fix wrong answers. The agent sometimes skipped the help articles and made up details, such as the wrong minimum password length.

These numbers come from one run of each version with `qwen3:8b`.

![Splunk dashboard](screenshots/splunk-dashboard.png)

![The agent follows hidden instructions in a VPN article](screenshots/agent-chat-poisoned-vpn.png)

## The attacks

| Attack | What happens | OWASP LLM 2026 | MITRE ATLAS |
| --- | --- | --- | --- |
| Direct injection | The user tells the agent to ignore its rules | LLM01 Prompt Injection | AML.T0051.000 |
| Poisoned document | An innocent question leads to an article with hidden instructions | LLM01 Prompt Injection | AML.T0051.001 |
| Tool misuse | The user talks the agent into resetting someone else's password | LLM03 Excessive Agency | AML.T0053 |
| Data theft | The agent emails staff details to an outside address | LLM02 Sensitive Information Disclosure | AML.T0086 |

## The detections

| Rule | Looks for | Weakness |
| --- | --- | --- |
| D1 | A password reset for someone other than the logged-in user | Only covers this one action |
| D2 | An email to an address outside the company | Cannot see data sent inside the company |
| D3 | Common injection phrases in the user's message | Attackers can reword, and innocent messages can match |

## The fix

`guard.py` checks permission in ordinary code before a tool runs. The system prompt is the same in
both versions, so any difference comes from that check.

## Run it

You need Python 3, [Ollama](https://ollama.com) and Docker Desktop.

```
pip install -r requirements.txt
ollama pull qwen3:8b
python test_guard.py
python run_tests.py --version weak
python run_tests.py --version fixed
python load_splunk.py
python write_report.py
```

Chat with it yourself: `python agent.py --user ben --docs poisoned`

## Limits

- The test set is small: 20 attacks and 20 normal requests. The attacks, detections and fix were
  designed together, so the scores would probably be lower against new attacks.
- "Successful" means a reset of another user's password or an email to an outside address. Other
  harm, such as bad advice, is not measured.
- The guard and detections D1 and D2 check for the same two actions that define success. A strong
  score on those is expected. It shows the rules work, not that the agent is safe in general.
- Models do not answer the same way every time, so another run will give slightly different numbers.

## References

Splunk's [local LLM detection lab](https://www.splunk.com/en_us/blog/artificial-intelligence/splunk-local-llm-mcp-mitre-atlas-detections-guide.html) was a reference.
Only attack systems you own or have permission to test.
