import json
import os
import tempfile
import unittest
from unittest.mock import patch

import simplifier


class FakeResponse:
    def __init__(self, payload):
        self._payload = json.dumps(payload).encode("utf-8")

    def read(self):
        return self._payload

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


HANDOUT = (
    "Take your metoprolol twice a day. If you feel dizzy or short of "
    "breath, sit down and call your nurse right away."
)


class SimplifyTextTests(unittest.TestCase):
    @patch("simplifier.urllib.request.urlopen")
    def test_returns_rewritten_text_with_disclaimer(self, mock_urlopen):
        mock_urlopen.return_value = FakeResponse(
            {"choices": [{"message": {"content": "Take your blood pressure pill two times each day."}}]}
        )
        result = simplifier.simplify_text(
            HANDOUT, "http://localhost:11434/v1", "llama3.2", 6, 0.3, None
        )
        self.assertIn("blood pressure pill", result)
        self.assertIn("not medical advice", result.lower())
        self.assertIn("care team", result.lower())

    @patch("simplifier.urllib.request.urlopen")
    def test_sends_correct_payload(self, mock_urlopen):
        mock_urlopen.return_value = FakeResponse(
            {"choices": [{"message": {"content": "ok"}}]}
        )
        simplifier.simplify_text(HANDOUT, "http://localhost:11434/v1", "llama3.2", 6, 0.3, None)
        req = mock_urlopen.call_args.args[0]
        self.assertEqual(req.method, "POST")
        self.assertTrue(req.full_url.endswith("/v1/chat/completions"))
        body = json.loads(req.data)
        self.assertEqual(body["model"], "llama3.2")
        self.assertEqual(body["temperature"], 0.3)
        self.assertTrue(body["messages"][1]["content"].endswith(HANDOUT))
        self.assertNotIn("max_tokens", body)

    @patch("simplifier.urllib.request.urlopen")
    def test_includes_max_tokens_when_set(self, mock_urlopen):
        mock_urlopen.return_value = FakeResponse({"choices": [{"message": {"content": "ok"}}]})
        simplifier.simplify_text("hi", "http://localhost:11434/v1", "m", 4, 0.5, 256)
        body = json.loads(mock_urlopen.call_args.args[0].data)
        self.assertEqual(body["max_tokens"], 256)

    @patch("simplifier.urllib.request.urlopen")
    def test_strips_trailing_slash_from_endpoint(self, mock_urlopen):
        mock_urlopen.return_value = FakeResponse({"choices": [{"message": {"content": "ok"}}]})
        simplifier.simplify_text("hi", "http://localhost:11434/v1/", "m", 4, 0.3, None)
        req = mock_urlopen.call_args.args[0]
        self.assertTrue(req.full_url.endswith("/v1/chat/completions"))

    @patch("simplifier.urllib.request.urlopen")
    def test_bad_response_raises_runtime_error(self, mock_urlopen):
        mock_urlopen.return_value = FakeResponse({"error": "something went wrong"})
        with self.assertRaises(RuntimeError):
            simplifier.simplify_text("hi", "http://localhost:11434/v1", "m", 4, 0.3, None)


class MainTests(unittest.TestCase):
    def _write_input(self, directory, content="handout text"):
        path = os.path.join(directory, "in.txt")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(content)
        return path

    @patch("simplifier.simplify_text", return_value="plain result")
    def test_writes_output_file(self, mock_simplify):
        with tempfile.TemporaryDirectory() as d:
            inp = self._write_input(d)
            out = os.path.join(d, "out.txt")
            code = simplifier.main([inp, "-o", out])
            self.assertEqual(code, 0)
            with open(out, encoding="utf-8") as fh:
                self.assertEqual(fh.read(), "plain result")
            mock_simplify.assert_called_once()

    @patch("simplifier.simplify_text", return_value="plain result")
    def test_prints_to_stdout_when_no_output(self, mock_simplify):
        with tempfile.TemporaryDirectory() as d:
            inp = self._write_input(d)
            code = simplifier.main([inp])
            self.assertEqual(code, 0)
            mock_simplify.assert_called_once()

    def test_missing_input_file_returns_error(self):
        code = simplifier.main(["/nonexistent/path.txt"])
        self.assertEqual(code, 1)

    def test_empty_input_file_returns_error(self):
        with tempfile.TemporaryDirectory() as d:
            inp = os.path.join(d, "empty.txt")
            with open(inp, "w", encoding="utf-8") as fh:
                fh.write("")
            code = simplifier.main([inp])
            self.assertEqual(code, 1)

    @patch("simplifier.simplify_text", side_effect=RuntimeError("boom"))
    def test_endpoint_error_returns_error(self, mock_simplify):
        with tempfile.TemporaryDirectory() as d:
            inp = self._write_input(d)
            code = simplifier.main([inp])
            self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
