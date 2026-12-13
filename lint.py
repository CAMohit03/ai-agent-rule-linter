#!/usr/bin/env python3
"""AI-agent rule linter: check an AI agent's output against a folder of rules.

Pure Python 3 standard library. See README.md for the rule file format.
"""
import argparse
import json
import re
import sys
from pathlib import Path

RULE_EXT = {".md", ".markdown", ".txt"}
OUT_EXT = {".md", ".markdown", ".txt", ".log", ".json", ".csv"}

# Built-in helpers: a rule can write  pattern: builtin:pan  instead of a regex.
BUILTINS = {
    "pan": r"\b[A-Z]{5}[0-9]{4}[A-Z]\b",
    "aadhaar": r"\b\d{4}[ -]?\d{4}[ -]?\d{4}\b",
    "otp": r"(?i)(?:\botp\b[^\n]{0,40}?\b\d{6}\b|\b\d{6}\b[^\n]{0,40}?\botp\b)",
}
KEYS = {"pattern", "unless", "window", "reason", "severity"}


def parse_rule_file(path):
    """Return a list of rule dicts from one .md/.txt file.

    Each '## Heading' starts a new rule. A file with no '## ' heading is one rule,
    named after its '# Heading' or its file name.
    """
    rules, cur, title = [], None, None
    fallback = path.stem.replace("-", " ").replace("_", " ").strip().capitalize()

    def new_rule(name):
        return {"name": name, "file": path.name, "pattern": None, "unless": None,
                "window": 0, "reason": "", "severity": "medium"}

    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line.startswith("## "):
            if cur is not None:
                rules.append(cur)
            cur = new_rule(line[3:].strip())
            continue
        if line.startswith("# ") and title is None:
            title = line[2:].strip()
        if ":" in line:
            key, _, val = line.partition(":")
            key = key.strip().lower().strip("`*")
            if key in KEYS:
                if cur is None:
                    cur = new_rule(title or fallback)
                val = val.strip()
                if len(val) >= 2 and val[0] == val[-1] == "`":
                    val = val[1:-1]
                if key == "window":
                    cur["window"] = int(val) if val.isdigit() else 0
                else:
                    cur[key] = val
    if cur is not None:
        rules.append(cur)
    return rules


def compile_pattern(value, rule_name):
    if value is None:
        return None
    if value.lower().startswith("builtin:"):
        name = value.split(":", 1)[1].strip().lower()
        if name not in BUILTINS:
            raise ValueError(f"Rule '{rule_name}': unknown builtin '{name}'")
        value = BUILTINS[name]
    try:
        return re.compile(value, re.MULTILINE)
    except re.error as e:
        raise ValueError(f"Rule '{rule_name}': bad regex {value!r}: {e}")


def load_rules(folder):
    folder = Path(folder)
    if not folder.is_dir():
        raise ValueError(f"Rules folder not found: {folder}")
    rules = []
    for p in sorted(folder.rglob("*")):
        if p.is_file() and p.suffix.lower() in RULE_EXT:
            rules.extend(parse_rule_file(p))
    out = []
    for r in rules:
        if not r["pattern"]:
            print(f"warning: rule '{r['name']}' ({r['file']}) has no pattern, skipped",
                  file=sys.stderr)
            continue
        r["re"] = compile_pattern(r["pattern"], r["name"])
        r["unless_re"] = compile_pattern(r["unless"], r["name"])
        out.append(r)
    return out


def collect_inputs(target):
    target = Path(target)
    if target.is_file():
        return [target]
    if target.is_dir():
        return sorted(p for p in target.rglob("*")
                      if p.is_file() and p.suffix.lower() in OUT_EXT)
    raise ValueError(f"Input not found: {target}")


def snippet(text, limit=120):
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 3] + "..."


def check_file(path, rules):
    """Check one output file. A match is excused if the rule's 'unless' regex is
    found on the same line, or anywhere within 'window' lines above/below it."""
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    found = []
    for rule in rules:
        w = rule["window"]
        for i, line in enumerate(lines):
            m = rule["re"].search(line)
            if not m:
                continue
            if rule["unless_re"] is not None:
                lo, hi = max(0, i - w), min(len(lines), i + w + 1)
                if any(rule["unless_re"].search(x) for x in lines[lo:hi]):
                    continue
            found.append({
                "rule": rule["name"], "rule_file": rule["file"],
                "severity": rule["severity"], "file": str(path), "line": i + 1,
                "match": m.group(0), "snippet": snippet(line),
                "reason": rule["reason"] or "Rule pattern matched.",
            })
    return found


def main(argv=None):
    ap = argparse.ArgumentParser(description="Lint AI-agent output against rule files.")
    ap.add_argument("--rules", required=True, help="folder of rule files (.md / .txt)")
    ap.add_argument("--input", required=True, help="agent output file, or a folder of them")
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    ap.add_argument("--version", action="version", version="agent-rule-linter 0.1.0")
    args = ap.parse_args(argv)

    try:
        rules = load_rules(args.rules)
        files = collect_inputs(args.input)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    violations = []
    for f in files:
        violations.extend(check_file(f, rules))
    violations.sort(key=lambda v: (v["file"], v["line"], v["rule"]))

    if args.json:
        print(json.dumps({"rules_checked": len(rules), "files_checked": len(files),
                          "violations": violations}, indent=2, ensure_ascii=False))
    else:
        for v in violations:
            print(f"[{v['severity'].upper()}] {v['file']}:{v['line']}  Rule: {v['rule']}")
            print(f"    match:   {v['match']}")
            print(f"    snippet: {v['snippet']}")
            print(f"    reason:  {v['reason']}")
            print()
        n = len(violations)
        status = "FAIL" if n else "PASS"
        print(f"{status}: {n} violation(s) in {len(files)} file(s), "
              f"checked against {len(rules)} rule(s).")
    return 1 if violations else 0


if __name__ == "__main__":
    sys.exit(main())
