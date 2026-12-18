# STATUS

## What was built

A local-first Python CLI (`simplifier.py`) that rewrites patient education
handouts into plain English at a configurable grade-school reading level. It
posts the handout text to an OpenAI-compatible chat-completions endpoint
(default Ollama at http://localhost:11434/v1, model llama3.2) and writes the
simplified result to a local file or stdout. Every output carries an
education-only disclaimer: not medical advice, diagnosis, or a substitute for
the care team's instructions. No API keys, no secrets, no patient data, no
network calls in tests, no `.github/workflows`.

Project files:
- `idea.md` - problem/who/today/alternatives/why/verdict (VERDICT: BUILD)
- `simplifier.py` - CLI and rewrite logic (stdlib only, no dependencies)
- `tests/test_simplifier.py` - 10 offline tests with a mocked endpoint
- `README.md` - usage with copy-paste commands, credits Asdale Dynamics, LLC
- `LICENSE` - MIT, Copyright (c) 2026 Asdale Dynamics, LLC
- `STATUS.md` - this file

## How to run

```bash
python3 simplifier.py handout.txt -o plain_handout.txt
python3 simplifier.py handout.txt -o plain_handout.txt --reading-level 4
python3 simplifier.py handout.txt --endpoint http://localhost:1234/v1 --model hermes-3
python3 simplifier.py handout.txt
```

## Verification results

- `python3 -m unittest discover -s tests -v` -> 10 tests, OK (mocked endpoint, offline, no keys)
- `python3 simplifier.py --help` -> runs and prints usage
- `python3 --version` -> 3.13.5
- Git initialized and committed as `6159c28` on `main`; no remote, nothing pushed

## Known gaps

- Real-model runs require a local OpenAI-compatible endpoint (Ollama or proxy); not bundled.
- Output quality depends on the local model; nurses should review simplified text before giving it to patients.
- Batch mode and DOCX/PDF input are out of scope for this version.
