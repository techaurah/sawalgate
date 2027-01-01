# SawalGate

A read-only auditor for agent skill packs, built by [TechAura](https://techaurah.com).

Agent skills now teach coding agents to interview users, write specs and review code. Almost all of them assume the user speaks English. Search the biggest skill packs for Urdu, Hindi or Roman Urdu and you will find nothing, even though millions of small business owners type Roman Urdu every day and get interviewed in English by their own agent. SawalGate (sawal means question) scans a folder of `SKILL.md` files and checks whether each skill tells the agent to talk to the user in the user's own language and script.

It is original TechAura code, standard library Python only, no network calls, and it never edits your skills. It audits, you decide.

## Usage

```bash
python sawalgate.py examples/good --fail-on high
python sawalgate.py examples/risky --json
python sawalgate.py path/to/your/skills
```

Exit code is 1 when `--fail-on` is set and a finding at or above that severity exists, so it drops straight into CI as a preflight gate.

## What it checks

- Language mirroring: the skill says to reply and ask questions in the user's own language
- Roman Urdu (ur-Latn) handling, so Roman Urdu users are not answered in English or forced into Urdu script
- Urdu script guidance: Nastaliq, RTL, readable numbers
- Hindi and Devanagari guidance, plus Hinglish
- Code-switching: mixed Roman Urdu and English technical terms kept as the user wrote them
- Identifier preservation: code, file names, commands and identifiers stay untranslated in any language
- Bilingual artifacts, such as an English spec with a Roman Urdu summary for the client
- A fallback when the user's language is unclear, such as asking once
- At least one example in Urdu or Devanagari script, so script handling is shown, not just claimed
- Frontmatter name and description present, no duplicate skill names, no secret-looking strings copied into skills

Every run ends with a Roman Urdu summary line.

## Why

The best skill packs are deliberately closed sets built around one person's workflow, and their maintainers reasonably decline translations they cannot verify. That leaves the interaction language gap open: a grilling skill that never says which language to grill in. The fix does not need translated files. One short rule, ask in the user's language and mirror their script, covers Roman Urdu, Urdu script, Hindi and Hinglish at once. SawalGate checks for that rule and its supporting details, so a fork or a local skill pack can prove it handles South Asian users properly before it ships.

## Tests

```bash
python -m unittest -v
```

CI runs on Ubuntu and Windows with Python 3.10 and 3.12.

## Licence

MIT. See [LICENSE](LICENSE).
