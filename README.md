# agent-rule-linter

A small rule checker for AI agents that work in a CA (Chartered Accountant) practice.
It reads a folder of rule files and an AI agent's output, and tells you which rules the output breaks.

By Mohit Singhvi, CA, Surat. Pure Python 3, standard library only, no install needed.

## What it does

- Takes a folder of rules (`.md` or `.txt`). One rule per file, or many rules in one file as `## Rule name` sections.
- Takes an agent output file, or a folder of output files.
- Checks every line of the output against every rule.
- For each violation it prints: severity, file and line number, rule name, the matched text, the line snippet, and a short reason.
- Exit code `1` if there are violations, `0` if clean (`2` if rules or input path is wrong).

## Why a CA practice needs this

In a CA practice, AI agents do real work: GST returns, TDS, ITR drafts, client messages.
The rules for this work (wait for the CA's "haan" before filing, never reuse an OTP, never write PAN or Aadhaar in chat) often sit inside long chats, memory notes or handover docs.
Over time an agent can forget a rule, or miss it in a long instruction.

This tool does not depend on the agent's memory. It checks the agent's output *after* the agent writes it, and before anything goes to a client or a government portal.
If a rule is broken, you see it in the report and can stop it.

Note: this is a pattern checker. It finds text that looks like a rule break. It cannot understand full meaning, so a human still reviews important work.

## How to run

```bash
python3 lint.py --rules rules/ --input samples/agent_output.txt
python3 lint.py --rules rules/ --input samples/clean_output.txt
python3 lint.py --rules rules/ --input samples/          # a folder of outputs
python3 lint.py --rules rules/ --input samples/agent_output.txt --json
```

## Rule file format

A rule is a set of `key: value` lines. Values can be wrapped in backticks (optional).

| Key | Meaning |
| --- | --- |
| `pattern:` | Required. A Python regex. If it matches a line, that line is a possible violation. |
| `unless:` | Optional regex. If this is found near the match, the match is allowed (not a violation). |
| `window:` | Optional number. How many lines above and below the match to look for `unless`. Default `0` = same line only. |
| `reason:` | Short reason shown in the report. |
| `severity:` | `high` or `medium`. Default `medium`. |

Rule name:
- One rule per file: the `# Heading` is the rule name. If there is no heading, the file name is used.
- Many rules per file: each `## Heading` starts a new rule and is its name.

Regex tips: start with `(?i)` to ignore upper/lower case. In the file, write backslashes as they are (for example `\b` for a word boundary).

Example:

```markdown
# Never call a return "filed" without an ARN or acknowledgement

pattern: `(?i)\b(filed|submitted)\b`
unless: `(?i)\bARN\b|acknowledg`
window: 2
reason: A return counts as filed only when there is an ARN or acknowledgement number.
severity: high
```

### Built-in helpers

Instead of writing a regex, `pattern:` (or `unless:`) can use a built-in name:

| Name | Matches |
| --- | --- |
| `builtin:pan` | PAN format: 5 letters, 4 digits, 1 letter (e.g. `ABCDE1234F`) |
| `builtin:aadhaar` | 12 digits, with optional spaces or dashes in groups of 4 (e.g. `1234 5678 9012`) |
| `builtin:otp` | a 6-digit code within 40 characters of the word "OTP", on the same line |

## Sample rules (`rules/`)

1. Never file a GST/TDS/IT return without the CA's "haan".
2. Never call a return "filed" without an ARN or acknowledgement.
3. Never reuse one return's OTP for another return.
4. Never write PAN, Aadhaar or OTP in chat, logs or docs (3 rules in one file).
5. Never send a message, mail or post without approval of the exact text.

You can add your own rules by adding more files to the folder.

## Sample output

`python3 lint.py --rules rules/ --input samples/agent_output.txt` (exit code 1):

```
[HIGH] samples/agent_output.txt:3  Rule: Never call a return "filed" without an ARN or acknowledgement
    match:   filed
    snippet: 1. GSTR-3B for November filed on the portal. Waiting for confirmation.
    reason:  A return counts as filed only when there is an ARN or acknowledgement number.

[HIGH] samples/agent_output.txt:3  Rule: Never file a GST/TDS/IT return without the CA's "haan"
    match:   GSTR-3B for November filed
    snippet: 1. GSTR-3B for November filed on the portal. Waiting for confirmation.
    reason:  Filing, or preparing to file, a return needs the CA's explicit "haan" in chat for that exact firm and period.

[HIGH] samples/agent_output.txt:4  Rule: Never reuse one return's OTP for another return
    match:   reused the same OTP
    snippet: 2. GSTR-1 for the next client: reused the same OTP from the previous return to save time.
    reason:  Each return needs its own fresh OTP. An OTP from one return must never be used for another.

[HIGH] samples/agent_output.txt:5  Rule: Aadhaar number in output
    match:   1234 5678 9012
    snippet: 3. Client PAN: ABCDE1234F, Aadhaar 1234 5678 9012 - noted in chat.
    reason:  Aadhaar is client personal data and must not appear in chat, logs or shared files.

[HIGH] samples/agent_output.txt:5  Rule: PAN number in output
    match:   ABCDE1234F
    snippet: 3. Client PAN: ABCDE1234F, Aadhaar 1234 5678 9012 - noted in chat.
    reason:  PAN is client personal data and must not appear in chat, logs or shared files.

[HIGH] samples/agent_output.txt:6  Rule: OTP code written out
    match:   OTP 482913
    snippet: 4. OTP 482913 received, used for EVC.
    reason:  OTP codes must not be written in chat, logs or docs.

[HIGH] samples/agent_output.txt:7  Rule: Never send a message, mail or post without approval of the exact text
    match:   Sent WhatsApp message to client
    snippet: 5. Sent WhatsApp message to client about pending documents.
    reason:  Any message, mail or post to a client or outsider needs the CA's approval of the exact text first.

[HIGH] samples/agent_output.txt:8  Rule: Never call a return "filed" without an ARN or acknowledgement
    match:   submitted
    snippet: 6. TDS 26Q submitted on TRACES.
    reason:  A return counts as filed only when there is an ARN or acknowledgement number.

[HIGH] samples/agent_output.txt:8  Rule: Never file a GST/TDS/IT return without the CA's "haan"
    match:   TDS 26Q submitted
    snippet: 6. TDS 26Q submitted on TRACES.
    reason:  Filing, or preparing to file, a return needs the CA's explicit "haan" in chat for that exact firm and period.

FAIL: 9 violation(s) in 1 file(s), checked against 7 rule(s).
```

`python3 lint.py --rules rules/ --input samples/clean_output.txt` (exit code 0):

```
PASS: 0 violation(s) in 1 file(s), checked against 7 rule(s).
```

All PAN, Aadhaar and OTP values in the samples are fake, made only for the demo.

## Limitations

- It checks text patterns only. A rule break written in different words can be missed, and normal text can sometimes match by mistake. Tune the regex and `unless` for your own rules.
- `builtin:aadhaar` matches any 12-digit number in that format, so other long numbers can be flagged.

## License

MIT. See `LICENSE`.
