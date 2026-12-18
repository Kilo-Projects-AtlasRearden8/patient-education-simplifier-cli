#!/usr/bin/env python3
"""Rewrite patient education handouts into plain English.

Reads a handout text file, rewrites it at a configurable grade-school
reading level through a local OpenAI-compatible endpoint (default Ollama),
and writes the result to a local file or stdout.

Education only. This tool never provides medical advice or diagnosis.
"""

import argparse
import json
import sys
import urllib.error
import urllib.request

DEFAULT_ENDPOINT = "http://localhost:11434/v1"
DEFAULT_MODEL = "llama3.2"
DEFAULT_READING_LEVEL = 6

DISCLAIMER = (
    "\n\n---\n"
    "This handout was rewritten for general health education only. "
    "It is not medical advice, diagnosis, or a substitute for your care "
    "team's instructions. Ask your doctor, nurse, or pharmacist about "
    "your specific situation before making changes to your medicines or "
    "care."
)


def system_prompt(reading_level):
    return (
        f"You rewrite patient education handouts into plain English at a "
        f"grade-{reading_level} reading level. Keep the meaning and any "
        f"important safety warnings, but use short sentences and everyday "
        f"words. Explain medical terms in simple language the first time "
        f"they appear. Do not add medical advice, diagnosis, or treatment "
        f"recommendations. Return only the rewritten handout text, nothing else."
    )


def build_messages(text, reading_level):
    return [
        {"role": "system", "content": system_prompt(reading_level)},
        {
            "role": "user",
            "content": "Here is the patient education handout to rewrite:\n\n" + text,
        },
    ]


def call_endpoint(endpoint, model, messages, temperature, max_tokens):
    url = endpoint.rstrip("/") + "/chat/completions"
    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
    }
    if max_tokens is not None:
        payload["max_tokens"] = max_tokens
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        body = resp.read()
    parsed = json.loads(body)
    try:
        return parsed["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise RuntimeError(f"Unexpected response from {url}: {body!r}") from exc


def simplify_text(text, endpoint, model, reading_level, temperature, max_tokens):
    messages = build_messages(text, reading_level)
    rewritten = call_endpoint(endpoint, model, messages, temperature, max_tokens)
    return rewritten.strip() + DISCLAIMER


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Rewrite patient education handouts into plain English.",
    )
    parser.add_argument("input", help="Path to the handout text file to simplify.")
    parser.add_argument(
        "-o",
        "--output",
        help="Path to write the simplified handout. Defaults to stdout.",
    )
    parser.add_argument(
        "--endpoint",
        default=DEFAULT_ENDPOINT,
        help=f"OpenAI-compatible endpoint base URL (default: {DEFAULT_ENDPOINT})",
    )
    parser.add_argument(
        "--model", default=DEFAULT_MODEL, help=f"Model name (default: {DEFAULT_MODEL})"
    )
    parser.add_argument(
        "--reading-level",
        type=int,
        default=DEFAULT_READING_LEVEL,
        help=f"Target grade-school reading level (default: {DEFAULT_READING_LEVEL})",
    )
    parser.add_argument(
        "--temperature", type=float, default=0.3, help="Sampling temperature (default: 0.3)"
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=None,
        help="Max tokens in the response (default: model default)",
    )
    args = parser.parse_args(argv)

    try:
        with open(args.input, "r", encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        print(f"Error reading input file: {exc}", file=sys.stderr)
        return 1

    if not text.strip():
        print("Error: input file is empty.", file=sys.stderr)
        return 1

    try:
        result = simplify_text(
            text, args.endpoint, args.model, args.reading_level,
            args.temperature, args.max_tokens,
        )
    except Exception as exc:
        print(f"Error calling model endpoint: {exc}", file=sys.stderr)
        return 1

    if args.output:
        try:
            with open(args.output, "w", encoding="utf-8") as fh:
                fh.write(result)
        except OSError as exc:
            print(f"Error writing output file: {exc}", file=sys.stderr)
            return 1
    else:
        print(result)

    return 0


if __name__ == "__main__":
    sys.exit(main())
