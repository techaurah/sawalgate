#!/usr/bin/env python3
"""SawalGate: audit agent skill packs for language-of-interaction guidance.

Read-only, standard library only, no network. Scans a folder of SKILL.md
files and checks whether each skill tells the agent to talk to the user in
the user's own language and script, instead of assuming English.
"""
import argparse
import json
import re
import sys
from pathlib import Path

URDU_RE = re.compile(r"[\u0600-\u06FF]")
DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|"
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----)"
)
SEVERITY = {"low": 1, "medium": 2, "high": 3}

# Each check: (code, severity, message, list of regex alternatives, any one passes)
BODY_CHECKS = [
    (
        "no-language-mirror",
        "high",
        "Skill never says to reply or ask questions in the user's language",
        [r"user'?s (own )?language", r"mirror (the )?(user|language)",
         r"same language as the user", r"reply in the language"],
    ),
    (
        "no-roman-urdu",
        "high",
        "No Roman Urdu handling: users who type Roman Urdu get English or forced Urdu script",
        [r"roman urdu", r"ur-latn", r"hinglish"],
    ),
    (
        "no-urdu-script",
        "medium",
        "No Urdu script guidance (Nastaliq, RTL) for users who write Urdu script",
        [r"nastaliq", r"urdu script", r"\burdu\b.*\brtl\b", r"\brtl\b.*\burdu\b"],
    ),
    (
        "no-hindi",
        "medium",
        "No Hindi or Devanagari guidance for Hindi-speaking users",
        [r"\bhindi\b", r"devanagari"],
    ),
    (
        "no-code-switching",
        "medium",
        "No code-switching guidance: mixed Roman Urdu and English technical terms may be 'corrected' away",
        [r"code[- ]switch", r"mixed language", r"mix(es|ing)? (roman urdu|urdu|hindi)"],
    ),
    (
        "no-identifier-preservation",
        "medium",
        "No rule to keep code, file names, commands and identifiers untranslated",
        [r"(keep|preserve|never translate|do not translate|don't translate)[^.]{0,60}"
         r"(code|identifier|file ?name|command|variable)"],
    ),
    (
        "no-bilingual-artifact",
        "low",
        "No bilingual artifact option, such as an English spec with an Urdu or Hindi summary for the client",
        [r"bilingual", r"(urdu|hindi|roman urdu) summary",
         r"summary in (urdu|hindi|roman urdu)"],
    ),
    (
        "no-language-fallback",
        "low",
        "No fallback when the user's language is unclear, such as asking once or defaulting to their last message",
        [r"if (the )?(language|script) is (unclear|unknown|ambiguous)",
         r"ask (once|which language)", r"unclear[^.]{0,40}language"],
    ),
]


def parse_frontmatter(text):
    fields = {}
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            for line in text[3:end].splitlines():
                if ":" in line and not line.startswith((" ", "\t")):
                    key, _, value = line.partition(":")
                    fields[key.strip().lower()] = value.strip().strip("\"'")
    return fields


def audit_skill(path, root):
    text = path.read_text(encoding="utf-8", errors="replace")
    lower = text.lower()
    fields = parse_frontmatter(text)
    rel = str(path.relative_to(root))
    findings = []

    def add(code, severity, message):
        findings.append({"file": rel, "code": code,
                         "severity": severity, "message": message})

    if not fields.get("name"):
        add("missing-name", "medium", "SKILL.md frontmatter has no name")
    if not fields.get("description"):
        add("missing-description", "medium",
            "SKILL.md frontmatter has no description, so agents cannot tell when to use it")
    elif len(fields["description"]) < 20:
        add("weak-description", "low", "Description is too short to trigger reliably")

    for code, severity, message, patterns in BODY_CHECKS:
        if not any(re.search(p, lower) for p in patterns):
            add(code, severity, message)

    if not URDU_RE.search(text) and not DEVANAGARI_RE.search(text):
        add("no-local-script-example", "low",
            "No example prompt or reply in Urdu or Devanagari script, so script handling is untested")

    if SECRET_RE.search(text):
        add("secret-looking-string", "high",
            "Secret-looking string inside a skill file; skills get copied into many repos")

    return {"file": rel, "name": fields.get("name", ""), "findings": findings}


def audit(root):
    root = Path(root)
    skill_files = sorted(root.rglob("SKILL.md"))
    skills = [audit_skill(p, root) for p in skill_files]
    findings = [f for s in skills for f in s["findings"]]

    names = [s["name"] for s in skills if s["name"]]
    for name in sorted({n for n in names if names.count(n) > 1}):
        findings.append({"file": "(pack)", "code": "duplicate-name",
                         "severity": "medium",
                         "message": f"Skill name '{name}' is used more than once in this pack"})

    if not skill_files:
        findings.append({"file": "(pack)", "code": "no-skills-found",
                         "severity": "high",
                         "message": "No SKILL.md files found under this path"})

    counts = {level: sum(1 for f in findings if f["severity"] == level)
              for level in SEVERITY}
    return {"root": str(root), "skills": len(skill_files),
            "counts": counts, "findings": findings}


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Audit a folder of SKILL.md files for language-of-interaction guidance.")
    parser.add_argument("path", help="Folder containing SKILL.md files")
    parser.add_argument("--json", action="store_true", help="Print JSON instead of text")
    parser.add_argument("--fail-on", choices=sorted(SEVERITY),
                        help="Exit 1 if a finding at or above this severity exists")
    args = parser.parse_args(argv)

    result = audit(args.path)
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        for f in result["findings"]:
            print(f"[{f['severity']}] {f['file']} {f['code']}: {f['message']}")
        c = result["counts"]
        print(f"Skills checked: {result['skills']}. Findings: "
              f"{c['high']} high, {c['medium']} medium, {c['low']} low.")
        if result["findings"]:
            print("Roman Urdu summary: kuch skills user ki zuban mein baat karne ki "
                  "hidayat nahi detin, pehle high findings theek karein.")
        else:
            print("Roman Urdu summary: sab skills user ki zuban aur script ka khayal "
                  "rakhti hain, koi masla nahi mila.")

    if args.fail_on:
        threshold = SEVERITY[args.fail_on]
        if any(SEVERITY[f["severity"]] >= threshold for f in result["findings"]):
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
