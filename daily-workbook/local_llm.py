#!/usr/bin/env python3
"""Runs the local model with llama.cpp, for machines where MLX can't run (Windows, Linux).

Built so the model can't end up online by accident:

  * No server. Each prompt starts llama.cpp's one-shot program, reads what it
    prints and lets it exit. No port is ever opened, and this file uses no
    network code at all.
  * The model is a .gguf file already on this disk. Anything that looks like a
    web address or a download is refused, llama.cpp is started with --offline,
    and settings that could make it download are stripped from its environment.
  * On Windows it refuses to start unless Windows Firewall blocks the program
    in both directions, so even a wrong option couldn't reach the network.

    python3 local_llm.py            # what's set up, what's missing, the firewall commands
    python3 local_llm.py test       # one short reply from the model

Where things are (environment variables override the defaults):
    WORKBOOK_LLAMA_EXE     the llama-completion program
    WORKBOOK_MODEL_DIR     the folder of .gguf files
    WORKBOOK_MODEL         the default model's file name
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

_EXE_NAME = "llama-completion.exe" if os.name == "nt" else "llama-completion"
DEFAULT_EXE   = Path(os.environ.get("WORKBOOK_LLAMA_EXE") or Path.home() / "llama.cpp" / _EXE_NAME)
MODEL_DIR     = Path(os.environ.get("WORKBOOK_MODEL_DIR") or Path.home() / "llama.cpp" / "models")
DEFAULT_MODEL = os.environ.get("WORKBOOK_MODEL") or "Qwen3-8B-Q4_K_M.gguf"

REQUIRE_FIREWALL = True   # Windows: don't run unless the program is blocked in and out
TIMEOUT_S = 1800          # the 27B model runs at about 1 token a second: slow, not stuck
CONTEXT_TOKENS = 8192     # room for the word lists in the story prompt

# How much of the model goes on the graphics card. "all" is about four times
# faster than "auto" for a model that fits (Qwen3 8B on a 6 GB card: 41 vs 10
# tokens a second), but it's a tight fit and has crashed on a long prompt; when
# that happens the run is repeated with "auto". For a model bigger than the
# card's memory, set "auto" here.
GPU_LAYERS = os.environ.get("WORKBOOK_GPU_LAYERS") or "all"
FITS_ON_CARD_BYTES = 5_500_000_000   # model files bigger than this always use "auto"
# Qwen3 (not 3.5 and later) ignores --reasoning off in this program but obeys
# this at the end of the prompt. Matched against the model's file name.
NO_THINK_SUFFIX = {"qwen3-": " /no_think"}

# Options for every run, checked against llama.cpp build 12868.
BASE_FLAGS = [
    "--offline",              # never download, never touch the network
    "--jinja",                # use the model's own chat template
    "--single-turn",          # answer once, then exit
    "--no-display-prompt",    # print the reply only
    "--simple-io",            # plain output, made for being run by another program
    "--special",              # print <think>/</think>: Qwen3.5 and later hide them otherwise,
                              # and without them there is no telling the thinking from the answer
    "--reasoning", "off",     # no thinking preamble: the workbook wants the answer
]
# Never passed on, whoever asks: each of these makes llama.cpp fetch something.
_DOWNLOAD_FLAGS = {"-mu", "--model-url", "-hf", "-hfr", "--hf-repo", "-hff", "--hf-file", "-hft",
                   "--hf-token", "-dr", "--docker-repo", "--spec-draft-hf"}
_FIREWALL_RULES = {"Outbound": "Workbook model: block outbound", "Inbound": "Workbook model: block inbound"}


class LocalModelError(RuntimeError):
    """`fatal` means trying again won't help (not set up, or refused for safety)."""
    fatal = False


class SetupError(LocalModelError):
    fatal = True


class NotLocalError(SetupError):
    """Running this would, or could, take the prompt off this computer."""


def resolve_model(model: str | os.PathLike | None = None) -> Path:
    """The .gguf file for a model name, which must already be on this disk."""
    name = str(model or DEFAULT_MODEL)
    if "://" in name or name.startswith("\\\\") or name.startswith("//"):
        raise NotLocalError(f"Refusing to use {name}: the model must be a file on this computer, "
                            "not a web or network address.")
    path = Path(name) if Path(name).is_absolute() else MODEL_DIR / name
    if path.suffix.lower() != ".gguf":
        raise NotLocalError(f"Refusing to use {name}: the model must be a .gguf file on this computer.")
    if not path.is_file():
        raise SetupError(f"Model file not found: {path}")
    return path


def _clean_env() -> dict:
    """The environment for llama.cpp, minus anything that could send it to the network."""
    env = {k: v for k, v in os.environ.items()
           if not k.upper().startswith("LLAMA_ARG_") and k.upper() not in ("HF_TOKEN", "HF_ENDPOINT")}
    env["LLAMA_ARG_OFFLINE"] = "1"
    return env


def firewall_commands(exe: Path) -> list[str]:
    """PowerShell commands (run as administrator) that cut the program off from the network."""
    return [f'New-NetFirewallRule -DisplayName "{name}" -Direction {direction} -Program "{exe}" -Action Block'
            for direction, name in _FIREWALL_RULES.items()]


_firewall_ok: dict[str, set] = {}


def blocked_directions(exe: Path) -> set[str]:
    """Which of Inbound / Outbound Windows Firewall blocks for this program (checked once per run)."""
    key = str(exe)
    if key not in _firewall_ok:
        _firewall_ok[key] = _read_firewall(exe)
    return _firewall_ok[key]


_FW_POLICY = r"SYSTEM\CurrentControlSet\Services\SharedAccess\Parameters\FirewallPolicy"
# A rule only counts if it has nothing narrowing it (a port, a profile, an address...).
_FW_PLAIN_FIELDS = {"action", "active", "dir", "app", "name", "desc", "embedctxt"}


def _read_firewall(exe: Path) -> set[str]:
    """Read the rules from the registry: asking Windows for them by command needs administrator rights.

    Counts a direction as blocked when the firewall is on for every network
    type and there is an enabled, unrestricted Block rule for this exact program.
    """
    try:
        import winreg
    except ImportError:
        return set()
    try:
        for profile in ("DomainProfile", "StandardProfile", "PublicProfile"):
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, rf"{_FW_POLICY}\{profile}") as k:
                if winreg.QueryValueEx(k, "EnableFirewall")[0] != 1:
                    return set()
        blocked, target = set(), os.path.normcase(os.path.normpath(str(exe)))
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, rf"{_FW_POLICY}\FirewallRules") as k:
            for i in range(winreg.QueryInfoKey(k)[1]):
                fields = dict(part.split("=", 1) for part in str(winreg.EnumValue(k, i)[1]).split("|") if "=" in part)
                fields = {name.lower(): value for name, value in fields.items()}
                app = os.path.normcase(os.path.normpath(os.path.expandvars(fields.get("app", ""))))
                if (app == target and fields.get("action") == "Block" and fields.get("active") == "TRUE"
                        and set(fields) <= _FW_PLAIN_FIELDS):
                    blocked.add({"In": "Inbound", "Out": "Outbound"}.get(fields.get("dir"), ""))
        return blocked & set(_FIREWALL_RULES)
    except OSError:
        return set()


def require_firewall(exe: Path) -> None:
    if os.name != "nt" or not REQUIRE_FIREWALL:
        return
    missing = [d.lower() for d in _FIREWALL_RULES if d not in blocked_directions(exe)]
    if missing:
        raise NotLocalError(
            f"Refusing to run {exe.name}: Windows Firewall isn't blocking its {' and '.join(missing)} "
            "traffic yet. In PowerShell as administrator, run:\n  " + "\n  ".join(firewall_commands(exe)))


def _launcher(exe: Path) -> list[str]:
    return [str(exe)]


def _tidy(text: str) -> str:
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    if "</think>" in text:   # some templates open the thinking in the prompt, so only the close shows
        text = text.rsplit("</think>", 1)[1]
    text = re.sub(r"<\|[a-z_]+\|>", "", text)   # chat-format markers --special also prints
    for trailer in ("[end of text]", "> EOF by user", "EOF by user"):
        text = text.replace(trailer, "")
    return text.strip()


_GGUF_SIZES = {0: 1, 1: 1, 2: 2, 3: 2, 4: 4, 5: 4, 6: 4, 7: 1, 10: 8, 11: 8, 12: 8}
_GGUF_FORMATS = {0: "<B", 1: "<b", 2: "<H", 3: "<h", 4: "<I", 5: "<i", 6: "<f", 7: "<?", 10: "<Q", 11: "<q", 12: "<d"}
_SAMPLING_FLAGS = {"temp": "--temp", "top_k": "--top-k", "top_p": "--top-p", "min_p": "--min-p",
                   "presence_penalty": "--presence-penalty", "repeat_penalty": "--repeat-penalty"}
# Thinking-mode settings from each model card (checked 1 December 2026), matched against the file name.
# Qwen3: temp 0.6. Qwen3.5: "general tasks" (presence penalty 1.5). Qwen3.8: Unsloth's guide.
THINKING_SAMPLING = {
    "qwen3-": {"temp": 0.6, "top_p": 0.95, "top_k": 20, "min_p": 0.0},
    "qwen3.5-": {"temp": 1.0, "top_p": 0.95, "top_k": 20, "min_p": 0.0, "presence_penalty": 1.5},
    "qwen3.8-": {"temp": 1.0, "top_p": 0.95, "top_k": 20, "min_p": 0.0, "presence_penalty": 0.0},
}


def model_sampling(model: str | os.PathLike | None = None) -> dict:
    """The sampling settings the model's makers recommend, read from the .gguf file's metadata.

    llama-completion (build 12868) does not apply these itself: it runs every
    model at its own defaults (temp 0.8, top_k 40, min_p 0.05). Qwen's thinking-mode
    settings leave min_p at 0, which the files don't store, so that is added. Models
    listed in THINKING_SAMPLING start from that, and the file's own values win.
    """
    import struct
    path = resolve_model(model)
    found = {"min_p": 0.0}
    found.update(next((s for key, s in THINKING_SAMPLING.items() if key in path.name.lower()), {}))
    with open(path, "rb") as f:
        if f.read(4) != b"GGUF":
            return {}
        f.read(4)
        _, count = struct.unpack("<QQ", f.read(16))

        def text():
            return f.read(struct.unpack("<Q", f.read(8))[0]).decode("utf-8", "replace")

        for _ in range(count):
            key = text()
            (kind,) = struct.unpack("<I", f.read(4))
            if kind == 8:
                text()
            elif kind == 9:
                item, n = struct.unpack("<I", f.read(4))[0], struct.unpack("<Q", f.read(8))[0]
                for _ in range(n) if item == 8 else ():
                    text()
                if item != 8:
                    f.seek(_GGUF_SIZES[item] * n, 1)
            else:
                value = struct.unpack(_GGUF_FORMATS[kind], f.read(_GGUF_SIZES[kind]))[0]
                name = key.removeprefix("general.sampling.")
                if key.startswith("general.sampling.") and name in _SAMPLING_FLAGS:
                    found[name] = round(value, 4)
    return found


def chat(prompt: str, model: str | os.PathLike | None = None, max_tokens: int = 1200,
         json_mode: bool = False, exe: Path | None = None, temperature: float | None = None,
         extra_flags: list[str] | None = None, schema: dict | None = None,
         grammar: str | None = None, think: bool = False, context: int | None = None,
         raw: bool = False, sampling: dict | None = None, answer_prefill: str | None = None) -> str:
    """One prompt in, the model's reply out. Starts llama.cpp, waits, and it's gone again.

    The reply can be held to a shape: `grammar` (llama.cpp's GBNF) is the
    strictest, `schema` (JSON schema) next, `json_mode` just "some JSON object".
    `think` lets the model reason first (slower, better on hard questions); the
    reasoning is cut from what comes back, so allow extra max_tokens for it.
    `sampling` sets temp/top_k/top_p/min_p/... (see `model_sampling`).
    `answer_prefill` writes the start of the model's own turn for it, for example
    "<think>\\nnotes\\n</think>\\n\\n" so it has to answer rather than think on. This
    builds the Qwen (ChatML) chat format by hand instead of using the model's template.
    """
    exe = Path(exe or DEFAULT_EXE)
    if not exe.is_file():
        raise SetupError(f"llama.cpp program not found: {exe}")
    model_path = resolve_model(model)
    extra = list(extra_flags or [])
    banned = [f for f in extra if f.split("=")[0] in _DOWNLOAD_FLAGS or "://" in f]
    if banned:
        raise NotLocalError(f"Refusing to pass {' '.join(banned)} to llama.cpp: that would download something.")
    require_firewall(exe)

    with tempfile.TemporaryDirectory(prefix="workbook-llm-") as tmp:
        prompt_file = Path(tmp) / "prompt.txt"
        suffix = next((s for key, s in NO_THINK_SUFFIX.items() if key in model_path.name.lower()), "")
        flags = list(BASE_FLAGS)
        if think or answer_prefill is not None:
            at = flags.index("--reasoning")
            del flags[at:at + 2]
        if answer_prefill is not None:
            prompt_file.write_text(f"<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n{answer_prefill}",
                                   encoding="utf-8")
            flags = [f for f in flags if f not in ("--jinja", "--single-turn")] + ["-no-cnv"]
        else:
            prompt_file.write_text(prompt + ("" if think else suffix), encoding="utf-8")
        cmd = _launcher(exe) + ["-m", str(model_path), "-f", str(prompt_file), "-n", str(max_tokens),
                                "-c", str(context or CONTEXT_TOKENS)] + flags
        for name, value in (sampling or {}).items():
            cmd += [_SAMPLING_FLAGS[name], str(value)]
        if temperature is not None:
            cmd += ["--temp", str(temperature)]
        if grammar:
            grammar_file = Path(tmp) / "grammar.gbnf"
            grammar_file.write_text(grammar, encoding="utf-8")
            cmd += ["--grammar-file", str(grammar_file)]
        elif schema or json_mode:
            schema_file = Path(tmp) / "schema.json"
            schema_file.write_text(json.dumps(schema or {"type": "object"}), encoding="utf-8")
            cmd += ["--json-schema-file", str(schema_file)]

        def run(layers: str):
            try:
                return subprocess.run(cmd + ["-ngl", layers] + extra, capture_output=True, timeout=TIMEOUT_S,
                                      stdin=subprocess.DEVNULL, env=_clean_env())
            except subprocess.TimeoutExpired:
                raise LocalModelError(f"llama.cpp gave no answer within {TIMEOUT_S // 60} minutes") from None
            except OSError as e:
                raise SetupError(f"Couldn't start {exe}: {e}") from None

        layers = GPU_LAYERS if model_path.stat().st_size <= FITS_ON_CARD_BYTES else "auto"
        done = run(layers)
        if done.returncode != 0 and layers != "auto" and b"CUDA error" in done.stderr:
            # The card ran out of room part-way: go again with llama.cpp choosing what fits.
            print("⚠ graphics card ran out of memory, retrying with fewer layers on it")
            done = run("auto")
    if done.returncode != 0:
        tail = done.stderr.decode("utf-8", "replace").strip().splitlines()[-6:]
        error = LocalModelError if b"CUDA error" in done.stderr else SetupError
        raise error(f"llama.cpp stopped with an error (exit {done.returncode}):\n  " + "\n  ".join(tail))
    text = done.stdout.decode("utf-8", "replace")
    return text if raw else _tidy(text)


def status() -> bool:
    exe, ready = DEFAULT_EXE, True
    print(f"{'✓' if exe.is_file() else '✗'} llama.cpp program: {exe}")
    ready &= exe.is_file()
    try:
        print(f"✓ model: {resolve_model()}")
    except LocalModelError as e:
        print(f"✗ model: {e}")
        ready = False
    if os.name == "nt" and REQUIRE_FIREWALL:
        blocked = blocked_directions(exe)
        for direction in _FIREWALL_RULES:
            print(f"{'✓' if direction in blocked else '✗'} firewall blocks {direction.lower()}")
        if len(blocked) < len(_FIREWALL_RULES):
            ready = False
            print("  In PowerShell as administrator, run:\n    " + "\n    ".join(firewall_commands(exe)))
    return ready


if __name__ == "__main__":
    ok = status()
    if sys.argv[1:2] == ["test"]:
        try:
            print(chat("Say hello in five words.", max_tokens=40))
        except LocalModelError as e:
            print(f"✗ {e}")
            sys.exit(1)
    sys.exit(0 if ok else 1)
