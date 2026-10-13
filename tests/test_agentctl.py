import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("agentctl", Path(__file__).parents[1] / "scripts/agentctl.py")
agent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(agent)


class AgentctlTests(unittest.TestCase):
    def fake_claude(self, root, expression):
        path = Path(root) / "fake-claude"
        path.write_text("#!" + sys.executable + "\nimport os,sys,json\n" + expression + "\n")
        path.chmod(0o700)
        return str(path)

    def prompt_file(self, root):
        path = Path(root) / "prompt.txt"
        path.write_text('Private synthetic prompt "quotes" and $(literal)\n')
        path.chmod(0o600)
        return path

    def test_pro_environment_removes_overrides_without_mutating_parent(self):
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "synthetic", "ANTHROPIC_AUTH_TOKEN": "synthetic",
                         "ANTHROPIC_BASE_URL": "https://not-used.test", "CLAUDE_CODE_USE_BEDROCK": "1",
                         "CLAUDE_CODE_BARE": "1", "CLAUDE_CODE_OAUTH_TOKEN": "synthetic"}):
            env = agent.pro_environment()
            for key in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL",
                        "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_BARE", "CLAUDE_CODE_OAUTH_TOKEN"):
                self.assertNotIn(key, env)
                self.assertIn(key, os.environ)

    def test_claude_prompt_stdin_normal_restricted_flags_private_answer(self):
        with tempfile.TemporaryDirectory() as tmp:
            prompt = self.prompt_file(tmp)
            code = """assert '--tools' in sys.argv and sys.argv[sys.argv.index('--tools')+1] == ''
assert '--strict-mcp-config' in sys.argv
assert sys.argv[sys.argv.index('--permission-mode')+1] == 'dontAsk'
assert '--append-system-prompt' in sys.argv
assert 'final answer in plain text' in sys.argv[sys.argv.index('--append-system-prompt')+1]
assert sys.argv[sys.argv.index('--setting-sources')+1] == ''
assert 'ANTHROPIC_API_KEY' not in os.environ
assert '$(literal)' in sys.stdin.read()
print(json.dumps({'type':'result','subtype':'success','is_error':False,'result':'Synthetic answer.'}))"""
            fake = self.fake_claude(tmp, code)
            with patch.object(agent, "need", return_value=fake), patch.object(agent, "private_dir", return_value=Path(tmp)), patch.dict(os.environ, {"ANTHROPIC_API_KEY": "synthetic"}):
                result = agent.claude_answer(prompt)
            self.assertEqual(Path(result["answer_path"]).read_text(), "Synthetic answer.\n")
            self.assertEqual(Path(result["answer_path"]).stat().st_mode & 0o777, 0o600)
            self.assertFalse(result["tools_enabled"])

    def test_claude_invalid_json_and_error_results(self):
        cases = ["print('not json')", "print(json.dumps({'type':'result','subtype':'success','is_error':True,'result':'Rejected'}))",
                 "print(json.dumps({'type':'result','subtype':'success','is_error':False,'result':''}))",
                 "print(json.dumps({'type':'result','subtype':'success','is_error':False,'result':'x'*8001}))"]
        for code in cases:
            with self.subTest(code=code), tempfile.TemporaryDirectory() as tmp:
                fake = self.fake_claude(tmp, code)
                with patch.object(agent, "need", return_value=fake), patch.object(agent, "private_dir", return_value=Path(tmp)), self.assertRaises(agent.AgentError):
                    agent.claude_answer(self.prompt_file(tmp))

    def test_claude_nonzero_keeps_diagnostics_private(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake = self.fake_claude(tmp, "sys.stderr.write('synthetic private diagnostic');sys.exit(2)")
            with patch.object(agent, "need", return_value=fake), patch.object(agent, "private_dir", return_value=Path(tmp)):
                try:agent.claude_answer(self.prompt_file(tmp))
                except agent.AgentError as exc:self.assertNotIn("synthetic private diagnostic", str(exc))
                else:self.fail("Expected command failure")
            files = list(Path(tmp).glob("*.claude.stderr"))
            self.assertEqual(len(files), 1)
            self.assertEqual(files[0].stat().st_mode & 0o777, 0o600)

    def test_claude_tool_markup_rejected_before_answer_file(self):
        for answer in ('<function_calls><invoke name="Write">text</invoke></function_calls>',
                       '<InVoKe name="Write"/>', '< / function_calls >',
                       '&lt;invoke name="Write"&gt;text&lt;/invoke&gt;',
                       '<tool_use>text</tool_use>', '<ant:invoke name="Write"/>'):
            with self.subTest(answer=answer), tempfile.TemporaryDirectory() as tmp:
                code = "print(json.dumps({'type':'result','subtype':'success','is_error':False,'result':" + repr(answer) + "}))"
                fake = self.fake_claude(tmp, code)
                with patch.object(agent, "need", return_value=fake), patch.object(agent, "private_dir", return_value=Path(tmp)), self.assertRaisesRegex(agent.AgentError, "tool-call markup"):
                    agent.claude_answer(self.prompt_file(tmp))
                self.assertEqual(list(Path(tmp).glob('*.answer.txt')), [])

    def test_spoken_answer_plain_text_and_fenced_code(self):
        self.assertEqual(agent.validate_spoken_answer('  Four.\n'), 'Four.')
        self.assertEqual(agent.validate_spoken_answer('Compare 3 < 5 and 5 > 3.'), 'Compare 3 < 5 and 5 > 3.')
        with self.assertRaisesRegex(agent.AgentError, 'fenced code'):
            agent.validate_spoken_answer('```xml\n<response>Example</response>\n```')

    def test_tts_tool_markup_refused_before_command(self):
        with tempfile.TemporaryDirectory() as tmp:
            text = Path(tmp) / 'text';text.write_text('<invoke name="Write">text</invoke>');text.chmod(0o600)
            with patch.object(agent, "need", return_value='fake-tts'), patch.object(agent.subprocess, 'run') as run:
                with self.assertRaisesRegex(agent.AgentError, 'tool-call markup'):
                    agent.speak(text)
                run.assert_not_called()

    def test_voice_tool_markup_stops_before_tts(self):
        with tempfile.TemporaryDirectory() as tmp:
            prompt = self.prompt_file(tmp)
            fake = self.fake_claude(tmp, "print(json.dumps({'type':'result','subtype':'success','is_error':False,'result':'<function_calls><invoke name=\"Write\"/></function_calls>'}))")
            with patch.object(agent, 'need', return_value=fake), patch.object(agent, 'private_dir', return_value=Path(tmp)), patch.object(agent, 'capture_speech', return_value={'transcript_path':str(prompt)}), patch.object(agent, 'speak') as tts:
                with self.assertRaisesRegex(agent.AgentError, 'failed during claude'):
                    agent.voice()
                tts.assert_not_called()

    def test_bounded_cli_stdout_cap(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out";err = Path(tmp) / "err"
            with self.assertRaisesRegex(agent.AgentError, "size limit"):
                agent.bounded_cli([sys.executable, "-c", "print('x'*2000)"], b"", os.environ.copy(), tmp, out, err, timeout=2, limit=1024)
            self.assertLessEqual(out.stat().st_size, 1024)

    def test_bounded_cli_timeout(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(agent.AgentError, "timed out"):
                agent.bounded_cli([sys.executable, "-c", "import time;time.sleep(2)"], b"", os.environ.copy(), tmp,
                                  Path(tmp) / "out", Path(tmp) / "err", timeout=0.05)

    def test_voice_success_receipt_and_timestamps(self):
        with tempfile.TemporaryDirectory() as tmp:
            prompt = self.prompt_file(tmp)
            answer = Path(tmp) / "answer";answer.write_text("Synthetic answer");answer.chmod(0o600)
            speech = {"transcript_path": str(prompt), "sha256": agent.digest(prompt)}
            response = {"answer_path": str(answer), "answer_sha256": agent.digest(answer)}
            with patch.object(agent, "private_dir", return_value=Path(tmp)), patch.object(agent, "capture_speech", return_value=speech), patch.object(agent, "claude_answer", return_value=response) as claude, patch.object(agent, "speak", return_value={"status": "tts_command_completed"}) as tts:
                receipt = agent.voice()
            claude.assert_called_once_with(str(prompt));tts.assert_called_once_with(str(answer))
            self.assertEqual(receipt["status"], "tts_command_completed")
            self.assertFalse(receipt["audibility_verified"])
            self.assertEqual([s["stage"] for s in receipt["steps"]], ["speech", "claude", "tts"])
            self.assertTrue(receipt["started_at"].endswith("Z"))
            self.assertTrue(receipt["completed_at"].endswith("Z"))
            path = Path(receipt["receipt_path"])
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            self.assertNotIn("Synthetic answer", path.read_text())

    def test_voice_stage_failures_record_and_stop(self):
        for stage in ("speech", "claude", "tts"):
            with self.subTest(stage=stage), tempfile.TemporaryDirectory() as tmp:
                speech = {"transcript_path": "private-fixture"}
                answer = {"answer_path": "private-answer"}
                with patch.object(agent, "private_dir", return_value=Path(tmp)), patch.object(agent, "capture_speech", side_effect=agent.AgentError("synthetic error") if stage == "speech" else None, return_value=speech) as stt, patch.object(agent, "claude_answer", side_effect=agent.AgentError("synthetic error") if stage == "claude" else None, return_value=answer) as claude, patch.object(agent, "speak", side_effect=agent.AgentError("synthetic error") if stage == "tts" else None, return_value={"status": "tts_command_completed"}) as tts:
                    with self.assertRaisesRegex(agent.AgentError, "failed during " + stage):agent.voice()
                receipt = __import__("json").loads(next(Path(tmp).glob("*.receipt.json")).read_text())
                self.assertEqual(receipt["failed_stage"], stage)
                self.assertEqual(receipt["status"], "failed")
                self.assertTrue(receipt["completed_at"].endswith("Z"))
                if stage == "speech":claude.assert_not_called()
                if stage != "tts":tts.assert_not_called()

    def test_environment_correction_does_not_mutate_parent(self):
        with patch.dict(os.environ, {"TMPDIR": "/tmp", "HOME": "/unchanged"}):
            env = agent.native_environment()
            self.assertEqual(env["TMPDIR"], str(agent.PREFIX / "tmp"))
            self.assertEqual(env["HOME"], "/unchanged")
            self.assertEqual(os.environ["TMPDIR"], "/tmp")

    def test_wrong_existing_binary_fails_closed(self):
        with patch.object(Path, "is_file", return_value=True), patch.object(agent, "digest", return_value="wrong"):
            with self.assertRaisesRegex(agent.AgentError, "runtime differs"):
                agent.check_opencode()

    def test_speech_is_plain_text_and_never_sent_to_model(self):
        with tempfile.TemporaryDirectory() as tmp:
            def capture(args, **kwargs):
                self.assertEqual(args, ["fake-stt"])
                self.assertNotIn("shell", kwargs)
                kwargs["stdout"].write(b'partial\n"literal JSON-looking transcript"\n')
                return subprocess.CompletedProcess(args, 0)
            with patch.object(agent, "need", return_value="fake-stt"), patch.object(agent, "private_dir", return_value=Path(tmp)), patch.object(agent.subprocess, "run", side_effect=capture) as run:
                result = agent.capture_speech()
            self.assertFalse(result["sent_to_model"])
            text = Path(result["transcript_path"]).read_text()
            self.assertEqual(text, '"literal JSON-looking transcript"\n')
            self.assertEqual(Path(result["transcript_path"]).stat().st_mode & 0o777, 0o600)
            self.assertEqual(run.call_count, 1)

    def test_empty_speech_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(agent, "need", return_value="fake-stt"), patch.object(agent, "private_dir", return_value=Path(tmp)), patch.object(agent.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)):
            with self.assertRaisesRegex(agent.AgentError, "No bounded speech"):
                agent.capture_speech()

    def test_speech_timeout_does_not_forward(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(agent, "need", return_value="fake-stt"), patch.object(agent, "private_dir", return_value=Path(tmp)), patch.object(agent.subprocess, "run", side_effect=subprocess.TimeoutExpired("fake-stt", 60)) as run:
            with self.assertRaisesRegex(agent.AgentError, "timed out"):
                agent.capture_speech()
            self.assertEqual(run.call_count, 1)

    def test_tts_uses_plain_stdin_without_command_interpolation(self):
        with tempfile.TemporaryDirectory() as tmp:
            text = Path(tmp) / "text"
            data = b'Literal $(touch /never) and "quotes"\n'
            text.write_bytes(data);text.chmod(0o600)
            def speak(args, **kwargs):
                self.assertEqual(args, ["fake-tts"])
                self.assertEqual(kwargs["input"], data)
                self.assertNotIn("shell", kwargs)
                return subprocess.CompletedProcess(args, 0)
            with patch.object(agent, "need", return_value="fake-tts"), patch.object(agent, "private_dir", return_value=Path(tmp)), patch.object(agent.subprocess, "run", side_effect=speak):
                self.assertEqual(agent.speak(text)["status"], "tts_command_completed")

    def test_input_permissions_and_symlink(self):
        with tempfile.TemporaryDirectory() as tmp:
            text = Path(tmp) / "text";text.write_text("Test")
            text.chmod(0o644)
            with self.assertRaises(agent.AgentError):agent.private_text(text)
            text.chmod(0o600)
            link = Path(tmp) / "link";link.symlink_to(text)
            with self.assertRaises(agent.AgentError):agent.private_text(link)
            self.assertEqual(agent.private_text(text), b"Test")

    def test_invalid_tts_input_fails_before_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            text = Path(tmp) / "text";text.chmod(0o600) if text.exists() else None
            for data in (b"", b"x" * 32769, b"bad\0text", b"\xff"):
                text.write_bytes(data);text.chmod(0o600)
                with patch.object(agent, "need", return_value="fake-tts"), patch.object(agent.subprocess, "run") as run:
                    with self.assertRaises(agent.AgentError):agent.speak(text)
                    run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
