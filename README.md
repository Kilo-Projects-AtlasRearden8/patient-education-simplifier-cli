# Patient Education Simplifier CLI

A friendly, local-first command-line tool that rewrites patient education handouts
into plain English at a configurable grade-school reading level.

Built for nurses, case managers, and patient educators who want to give
patients discharge instructions they can actually understand — without sending
sensitive text to third-party cloud services.

**Education only.** This tool never provides medical advice, diagnosis, or
treatment recommendations. Every output includes a clear disclaimer telling
readers to ask their care team about their specific situation.

Credit: Asdale Dynamics, LLC

---

## Why this exists

Hospital discharge handouts are often written at a college reading level,
full of medical jargon like "myocardial infarction" or "hypertension."
Patients go home confused about how to take their medicines or when to call
their nurse.

Nurses and educators currently have two bad options:
- Hand out the jargon-heavy sheets anyway
- Spend 10–15 minutes per patient manually rewriting paragraphs during an
  already rushed visit

This tool gives you a third option: run a local AI model (via Ollama or any
OpenAI-compatible endpoint) to rewrite the handout in seconds. The output
stays on your machine. No API keys, no cloud accounts, no per-use costs.

---

## Quick start

### Prerequisites

- Python 3.8+
- A local OpenAI-compatible endpoint (default: Ollama at `http://localhost:11434/v1`)

If you don't have Ollama running, install it from [ollama.com](https://ollama.com)
and pull a model:

```bash
ollama pull llama3.2
ollama serve
```

### Basic usage

```bash
python3 simplifier.py handout.txt -o plain_handout.txt
```

This reads `handout.txt`, sends it to your local Ollama (default model
`llama3.2`, grade 6 reading level), and writes the simplified version to
`plain_handout.txt`.

### Common options

**Change the reading level** (1–12, default 6):

```bash
python3 simplifier.py handout.txt -o plain_handout.txt --reading-level 4
```

**Use a different endpoint or model** (e.g., LM Studio, vLLM, or a remote
OpenAI-compatible API):

```bash
python3 simplifier.py handout.txt -o plain_handout.txt \
  --endpoint http://localhost:1234/v1 \
  --model hermes-3 \
  --reading-level 5 \
  --temperature 0.2
```

**Print to stdout instead of a file:**

```bash
python3 simplifier.py handout.txt
```

---

## Example

**Input** (`handout.txt`):

```
Take your metoprolol twice daily. Monitor for bradycardia, hypotension,
or dyspnea. If you experience syncope, seek immediate medical attention.
Administer with food to minimize GI upset.
```

**Output** (`plain_handout.txt`):

```
Take your blood pressure pill two times each day. Watch for a slow
heartbeat, low blood pressure, or trouble breathing. If you faint, get
help right away. Take it with food to avoid an upset stomach.

---

This handout was rewritten for general health education only. It is not
medical advice, diagnosis, or a substitute for your care team's
instructions. Ask your doctor, nurse, or pharmacist about your specific
situation before making changes to your medicines or care.
```

---

## How it works

1. **Reads** the handout text from your input file
2. **Sends** it as a chat completion to `{endpoint}/chat/completions` with a
   system prompt asking the model to rewrite at the target grade-school
   reading level using short sentences and everyday words, while keeping
   safety warnings and explaining medical terms simply
3. **Appends** an education-only disclaimer to the output
4. **Writes** the result to `--output` or prints it to stdout

No API keys are required when using a local Ollama endpoint. No patient
text is sent to any third-party cloud service; everything stays on your
machine.

---

## Configuration

| Option | Default | Description |
|--------|---------|-------------|
| `--endpoint` | `http://localhost:11434/v1` | OpenAI-compatible API base URL |
| `--model` | `llama3.2` | Model name to use |
| `--reading-level` | `6` | Target grade level (1–12) |
| `--temperature` | `0.3` | Sampling temperature (lower = more consistent) |
| `--max-tokens` | (model default) | Maximum tokens in response |

---

## Tests

Run the offline test suite (uses a mock endpoint, no keys, no network):

```bash
python3 -m unittest discover -s tests -v
```

All 10 tests should pass. Tests cover:
- Correct payload sent to the endpoint
- Disclaimer appended to output
- Reading level and model parameters passed through
- Error handling for missing/empty input files
- Error handling for bad endpoint responses

---

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.

See [LICENSE](LICENSE) for full text.

Credit: Asdale Dynamics, LLC