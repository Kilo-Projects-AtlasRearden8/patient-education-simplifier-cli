# Patient Education Simplifier CLI

A local-first command-line tool that rewrites patient education handouts
into plain English at a configurable grade-school reading level. It sends
handout text to a self-hosted OpenAI-compatible endpoint (default Ollama on
localhost:11434) and writes the simplified result to a local file or stdout.

Built for nurses, case managers, and patient educators who want to give
patients discharge instructions they can actually understand.

**Education only.** This tool never provides medical advice, diagnosis, or
treatment recommendations. Every output includes a disclaimer telling readers
to ask their care team about their specific situation.

Credit: Asdale Dynamics, LLC

## Usage

Install nothing beyond Python 3. Run the module directly:

```bash
python3 simplifier.py handout.txt -o plain_handout.txt
```

Simplify a handout with the default Ollama endpoint (grade 6 reading level):

```bash
python3 simplifier.py handout.txt -o plain_handout.txt
```

Use a different reading level:

```bash
python3 simplifier.py handout.txt -o plain_handout.txt --reading-level 4
```

Point at a different OpenAI-compatible endpoint:

```bash
python3 simplifier.py handout.txt -o plain_handout.txt \
  --endpoint http://localhost:1234/v1 \
  --model hermes-3 \
  --reading-level 5 \
  --temperature 0.2
```

Print the result to stdout instead of a file:

```bash
python3 simplifier.py handout.txt
```

## How it works

1. Reads the handout text from `--input`.
2. Sends it as a chat completion to `{endpoint}/chat/completions` with a
   system prompt that asks the model to rewrite at the target grade-school
   reading level using short sentences and everyday words, while keeping
   safety warnings and explaining medical terms simply.
3. Appends an education-only disclaimer to the output.
4. Writes the result to `--output` or prints it to stdout.

No API keys are required when using a local Ollama endpoint. No patient
text is sent to any third-party cloud service; everything stays on your
machine.

## Tests

Run the offline test suite (uses a mock endpoint, no keys, no network):

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.

Credit: Asdale Dynamics, LLC
