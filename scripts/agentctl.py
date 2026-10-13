#!/usr/bin/env python3
"""S26 entry point for existing assistants and explicit Termux voice capture/playback."""
import argparse
import datetime as dt
import hashlib
import html
import json
import os
from pathlib import Path
import re
import shutil
import selectors
import signal
import stat
import subprocess
import sys
import tempfile
import time

PREFIX = Path("/data/data/com.termux/files/usr")
LAUNCHER_SHA = "98a1209a9a2acefe9d3edf3b165022dbe5b094ce4777fa6594a02a2e3655319b"
BACKEND_SHA = "ef8514274321679d97f1c7f2ad251890d7f073f2fca743859f379bff55085ac8"
CLAUDE_OUTPUT_LIMIT = 128 * 1024
CLAUDE_TIMEOUT = 90
SPOKEN_ANSWER_INSTRUCTION = (
    "Return only your final answer in plain text suitable for spoken playback. "
    "Keep it concise. You have no tools in this turn. Do not simulate tool calls, "
    "file writes, execution, XML, JSON, fenced code, or a planning workflow. "
    "If an action requires a tool, state that limitation in ordinary spoken language."
)
TOOL_MARKUP = re.compile(
    r"<\s*/?\s*(?:[A-Za-z_][\w.-]*:)?(?:function_calls?|invoke|tool_calls?|tool_use)\b",
    re.IGNORECASE,
)


class AgentError(ValueError):
    pass


def digest(path):
    value = hashlib.sha256()
    with Path(path).open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            value.update(chunk)
    return value.hexdigest()


def check_opencode():
    launcher = PREFIX / "bin/opencode"
    backend = Path.home() / ".local/share/opencode-termux/bin/opencode"
    loader = PREFIX / "glibc/lib/ld-linux-aarch64.so.1"
    try:
        if not loader.is_file() or digest(launcher) != LAUNCHER_SHA or digest(backend) != BACKEND_SHA:
            raise AgentError("OpenCode runtime differs from the qualified S26 pin")
    except OSError:
        raise AgentError("Qualified OpenCode runtime is unavailable") from None
    return str(launcher)


def native_environment():
    env = os.environ.copy()
    # Android cannot create /tmp. Scope this correction to the launched process.
    env["TMPDIR"] = str(PREFIX / "tmp")
    return env


def private_dir():
    root = Path.home() / ".local/share/statestack/voice"
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    if root.is_symlink() or not root.is_dir() or root.stat().st_uid != os.getuid():
        raise AgentError("Private voice directory is invalid")
    root.chmod(0o700)
    return root


def private_output(root, suffix):
    fd, name = tempfile.mkstemp(prefix="voice-", suffix=suffix, dir=root)
    os.chmod(name, 0o600)
    return os.fdopen(fd, "wb"), Path(name)


def need(name):
    command = shutil.which(name)
    if not command:
        raise AgentError("Required command unavailable: " + name)
    return command


def capture_speech():
    """Termux STT outputs plain text. Capture it locally; never interpret it as code or JSON."""
    command = need("termux-speech-to-text")
    root = private_dir()
    out, output = private_output(root, ".speech.stdout")
    err, errors = private_output(root, ".speech.stderr")
    try:
        with out, err:
            result = subprocess.run([command], stdout=out, stderr=err, env=native_environment(), timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        raise AgentError("Speech capture failed or timed out; inspect private voice diagnostics") from None
    if result.returncode:
        raise AgentError("Speech capture failed; inspect private voice diagnostics")
    try:
        raw = output.read_bytes()
        if len(raw) > 32768:
            raise AgentError("Speech response exceeds the size limit")
        lines = [line.strip() for line in raw.decode("utf-8").splitlines() if line.strip()]
    except UnicodeError:
        raise AgentError("Speech response is not UTF-8 text") from None
    if not lines or len(lines[-1]) > 4000:
        raise AgentError("No bounded speech transcript returned; check Android permissions")
    text = lines[-1]
    if any(not c.isprintable() for c in text):
        raise AgentError("Speech response contains control characters")
    saved, transcript = private_output(root, ".transcript.txt")
    with saved:
        saved.write((text + "\n").encode())
    return {"transcript_path": str(transcript), "characters": len(text), "sha256": digest(transcript),
            "raw_output_path": str(output), "diagnostic_path": str(errors), "sent_to_model": False}


def private_text(path):
    try:
        fd = os.open(Path(path).expanduser(), os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    except OSError:
        raise AgentError("Private text file unavailable") from None
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode) != 0o600 or info.st_uid != os.getuid():
            raise AgentError("Text input must be an owned regular mode-0600 file")
        data = os.read(fd, 32769)
        if not data.strip() or len(data) > 32768:
            raise AgentError("Text input is empty or exceeds the size limit")
        try:
            data.decode("utf-8")
        except UnicodeError:
            raise AgentError("Text input is not UTF-8") from None
        if b"\0" in data:
            raise AgentError("Text input contains NUL")
        return data
    finally:
        os.close(fd)


def speak(path):
    command = need("termux-tts-speak")
    data = private_text(path)
    validate_spoken_answer(data.decode("utf-8"))
    root = private_dir()
    out, output = private_output(root, ".tts.stdout")
    err, errors = private_output(root, ".tts.stderr")
    try:
        with out, err:
            result = subprocess.run([command], input=data, stdout=out, stderr=err, env=native_environment(), timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        raise AgentError("TTS failed or timed out; inspect private voice diagnostics") from None
    if result.returncode:
        raise AgentError("TTS failed; inspect private voice diagnostics")
    return {"status": "tts_command_completed", "text_sha256": hashlib.sha256(data).hexdigest(),
            "diagnostic_path": str(errors), "output_path": str(output)}


def pro_environment():
    """Use the existing CLI account login; discard environment API/provider overrides."""
    env = native_environment()
    for name in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL",
                 "CLAUDE_CODE_OAUTH_TOKEN", "CLAUDE_CODE_OAUTH_TOKEN_FILE_DESCRIPTOR",
                 "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX", "CLAUDE_CODE_USE_FOUNDRY",
                 "CLAUDE_CODE_BARE", "CLAUDE_CODE_SIMPLE"):
        env.pop(name, None)
    env["CLAUDE_CONFIG_DIR"] = str(Path.home() / ".claude")
    return env


def bounded_cli(args, prompt, env, cwd, output, errors, timeout=CLAUDE_TIMEOUT, limit=CLAUDE_OUTPUT_LIMIT):
    """Read stdout incrementally with a hard byte cap and deadline; stderr stays private."""
    process = None
    deadline = time.monotonic() + timeout
    try:
        with output.open("wb") as out, errors.open("wb") as err, selectors.DefaultSelector() as selector, tempfile.TemporaryFile(dir=cwd) as input_file:
            input_file.write(prompt)
            input_file.seek(0)
            process = subprocess.Popen(args, stdin=input_file, stdout=subprocess.PIPE, stderr=err,
                                       env=env, cwd=cwd, start_new_session=True)
            assert process.stdout is not None
            selector.register(process.stdout, selectors.EVENT_READ)
            size = 0
            while selector.get_map():
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise AgentError("Claude response timed out")
                for key, _ in selector.select(min(remaining, 1)):
                    chunk = os.read(key.fileobj.fileno(), min(4096, limit - size + 1))
                    if not chunk:
                        selector.unregister(key.fileobj)
                        continue
                    if size + len(chunk) > limit:
                        raise AgentError("Claude response exceeded the size limit")
                    out.write(chunk)
                    size += len(chunk)
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise AgentError("Claude response timed out")
            code = process.wait(timeout=remaining)
            if code:
                raise AgentError("Claude command failed; inspect private voice diagnostics")
    except subprocess.TimeoutExpired:
        raise AgentError("Claude response timed out") from None
    except OSError:
        raise AgentError("Claude command unavailable or failed") from None
    finally:
        if process is not None:
            if process.poll() is None:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait()
            for stream in (process.stdin, process.stdout):
                if stream is not None and not stream.closed:
                    stream.close()


def validate_spoken_answer(answer):
    """Reject simulated tool transcripts before storing an answer or invoking TTS."""
    if not isinstance(answer, str) or not answer.strip() or len(answer) > 8000:
        raise AgentError("Claude answer is empty or exceeds the size limit")
    if any(not c.isprintable() and c not in "\n\r\t" for c in answer):
        raise AgentError("Claude answer contains control characters")
    if TOOL_MARKUP.search(html.unescape(answer)):
        raise AgentError("Spoken answer contains tool-call markup")
    if "```" in answer or "~~~" in answer:
        raise AgentError("Spoken answer contains fenced code")
    return answer.strip()


def claude_answer(transcript):
    command = need("claude")
    prompt = private_text(transcript)
    root = private_dir()
    out, output = private_output(root, ".claude.stdout.json")
    err, errors = private_output(root, ".claude.stderr")
    out.close();err.close()
    args = [command, "-p", "--tools", "", "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
            "--output-format", "json", "--setting-sources", "", "--permission-mode", "dontAsk",
            "--append-system-prompt", SPOKEN_ANSWER_INSTRUCTION]
    bounded_cli(args, prompt, pro_environment(), root, output, errors)
    try:
        result = json.loads(output.read_bytes())
    except (ValueError, UnicodeError, RecursionError):
        raise AgentError("Claude returned invalid JSON") from None
    if (not isinstance(result, dict) or result.get("type") != "result" or result.get("subtype") != "success"
            or result.get("is_error") is not False):
        raise AgentError("Claude did not return a successful result")
    answer = validate_spoken_answer(result.get("result"))
    stream, path = private_output(root, ".answer.txt")
    with stream:
        stream.write((answer.strip() + "\n").encode())
    return {"status": "claude_result_received", "answer_path": str(path), "answer_sha256": digest(path),
            "answer_characters": len(answer.strip()), "output_path": str(output),
            "output_sha256": digest(output), "diagnostic_path": str(errors), "tools_enabled": False}


def timestamp():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def voice():
    """One explicit voice turn; normal Android permission prompts remain in force."""
    root = private_dir()
    stream, path = private_output(root, ".receipt.json")
    stream.close()
    receipt = {"schema": "statestack.voice-turn.v1", "started_at": timestamp(), "status": "running", "steps": [],
               "receipt_path": str(path), "audibility_verified": False}
    stage = "speech"
    def save():
        path.write_text(json.dumps(receipt, indent=2) + "\n")
        path.chmod(0o600)
    save()
    try:
        started = timestamp()
        speech = capture_speech()
        receipt["steps"].append({"stage": stage, "started_at": started, "completed_at": timestamp(),
                                  "status": "transcript_captured", "evidence": speech})
        save()
        stage = "claude"
        started = timestamp()
        answer = claude_answer(speech["transcript_path"])
        receipt["steps"].append({"stage": stage, "started_at": started, "completed_at": timestamp(),
                                  "status": "claude_result_received", "evidence": answer})
        save()
        stage = "tts"
        started = timestamp()
        spoken = speak(answer["answer_path"])
        receipt["steps"].append({"stage": stage, "started_at": started, "completed_at": timestamp(),
                                  "status": spoken["status"], "evidence": spoken})
        receipt["status"] = "tts_command_completed"
        receipt["completed_at"] = timestamp()
        save()
        return receipt
    except (AgentError, OSError, subprocess.TimeoutExpired):
        receipt["steps"].append({"stage": stage, "started_at": started, "completed_at": timestamp(), "status": "failed"})
        receipt["status"] = "failed"
        receipt["failed_stage"] = stage
        receipt["completed_at"] = timestamp()
        save()
        raise AgentError("Voice pipeline failed during " + stage + "; receipt: " + str(path)) from None


def doctor():
    launcher = check_opencode()
    result = subprocess.run([launcher, "--version"], env=native_environment(), capture_output=True, text=True, timeout=15)
    if result.returncode or result.stdout.strip() != "1.18.23":
        raise AgentError("OpenCode qualified version smoke check failed")
    return {"opencode": "1.18.23", "opencode_runtime": "existing glibc compatibility layer",
            "tmpdir": str(PREFIX / "tmp"),
            "commands": {name: bool(shutil.which(name)) for name in
                         ["claude", "sessions", "termux-speech-to-text", "termux-tts-speak"]},
            "voice_permissions": "not tested", "provider_authentication": "not changed"}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Existing S26 assistants and private explicit voice input/output")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("doctor")
    commands.add_parser("stt", help="Capture speech into a private plain-text file; does not send it to a model")
    commands.add_parser("voice", help="One explicit speech→existing Claude account→TTS turn")
    tts = commands.add_parser("tts", help="Speak a supplied private plain-text file")
    tts.add_argument("file")
    for name in ("claude", "opencode", "context"):
        cmd = commands.add_parser(name, help="Run the existing command with normal permissions")
        cmd.add_argument("args", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    try:
        if args.command == "doctor":
            result = doctor()
        elif args.command == "stt":
            result = capture_speech()
        elif args.command == "voice":
            result = voice()
        elif args.command == "tts":
            result = speak(args.file)
        else:
            command = check_opencode() if args.command == "opencode" else need("sessions" if args.command == "context" else "claude")
            values = (["context"] if args.command == "context" else []) + args.args
            if values and values[0] == "--":
                values = values[1:]
            os.execve(command, [command, *values], native_environment())
            return 0
        print(json.dumps(result))
        return 0
    except (AgentError, OSError, subprocess.TimeoutExpired) as exc:
        print(str(exc) if isinstance(exc, AgentError) else "Agent command failed", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
