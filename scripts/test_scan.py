"""Run: python3 -m unittest discover -s scripts"""

import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import scan  # noqa: E402


class ScanTest(unittest.TestCase):
    def found(self, **sources):
        with tempfile.TemporaryDirectory() as tmp:
            for name, text in sources.items():
                path = Path(tmp) / name.replace("__", "/").replace("_dot_", ".")
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
            return scan.scan(Path(tmp))[0]

    def test_dated_and_bedrock_ids_resolve_to_the_same_family(self):
        found = self.found(
            a_dot_py='m = "claude-sonnet-4-5-20250929"\nn = "us.anthropic.claude-3-haiku-20240307-v1:0"\n',
            b_dot_env="MODEL=gemini-2.0-flash\n",
        )
        self.assertEqual([f[0] for f in found], ["FIX", "CHECK", "FIX"])
        self.assertEqual(
            [f[4].split("-> ")[1].split(" (")[0] for f in found],
            ["claude-sonnet-5-5", "claude-haiku-5-5", "gemini-helium"],
        )

    def test_params_only_in_llm_files_and_secrets_stay_unprinted(self):
        found = self.found(
            weather_dot_py="temperature = 21\n",
            llm_dot_py='client = anthropic.Anthropic(api_key="sk-secret"); temperature=1\n',
            _dot_claude__skill_dot_md="claude-2\n",
        )
        self.assertEqual([(f[1], f[3]) for f in found], [("llm.py", "temperature")])
        self.assertNotIn("sk-secret", str(found))

    def test_target_dependent_settings_do_not_fail_the_scan(self):
        found = self.found(a_dot_py='anthropic; model="claude-haiku-4-5"; budget_tokens=1024\n', b_dot_env="MODEL=o3\n")
        self.assertEqual([(f[0], f[3]) for f in found], [("CHECK", "budget_tokens"), ("FIX", "o3")])

    def test_settings_are_found_without_a_provider_word_and_across_lines(self):
        found = self.found(
            a_dot_py='client.messages.create(\n  model=cfg.model,\n  tool_choice={\n    "type": "tool",\n  },\n'
                     '  thinking={\n    "type": "disabled",\n  },\n)\n',
            b_dot_ts="openai; x = { toolChoice: { type: 'any' }, maxTokens: 256 }\n",
        )
        self.assertEqual(
            [(f[1], f[2], f[3]) for f in found],
            [("a.py", 3, "tool_choice=tool"), ("a.py", 6, "thinking=disabled"),
             ("b.ts", 1, "toolChoice: { type: any"), ("b.ts", 1, "maxTokens: 256")],
        )

    def test_prefixed_flag_and_dated_o_series_ids(self):
        found = self.found(
            a_dot_sh='run --model o3\nM=openrouter/openai/o4-mini\nMODEL=o1-2024-12-17\nx="model=\\"o3\\""\n',
        )
        self.assertEqual([f[3] for f in found], ["o3", "o4-mini", "o1", "o3"])

    def test_output_is_capped_per_file_and_long_lines_finish(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "h.csv").write_text("gpt-5\n" * 25)
            (Path(tmp) / "min.js").write_text("model" * 100_000)
            sys.argv, out = ["scan", tmp], io.StringIO()
            with self.assertRaises(SystemExit), contextlib.redirect_stdout(out):
                scan.main()
        self.assertEqual(out.getvalue().count("h.csv:"), 21)
        self.assertIn("5 more not shown", out.getvalue())
        self.assertIn("25 to fix", out.getvalue())

    def test_unreadable_and_special_files_are_reported_not_fatal(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.mkfifo(Path(tmp) / "pipe")
            (Path(tmp) / "locked.py").write_text("gpt-5")
            (Path(tmp) / "locked.py").chmod(0)
            (Path(tmp) / "big.json").write_text("x" * 1_000_001)
            (Path(tmp) / "gone").symlink_to("nowhere")
            found, _, skipped = scan.scan(Path(tmp))
            self.assertEqual(found, [])
            self.assertEqual(sorted(Path(s).name for s in skipped), ["big.json", "locked.py"])

    def test_exit_code_marks_what_fails_today(self):
        demo = Path(__file__).parent.parent / "examples" / "demo-app"
        for path, code in ((demo, 1), (demo.parent.parent / "harness", 0)):
            sys.argv = ["scan", str(path)]
            with self.assertRaises(SystemExit) as stop, contextlib.redirect_stdout(io.StringIO()):
                scan.main()
            self.assertEqual(stop.exception.code, code, path)


if __name__ == "__main__":
    unittest.main()
