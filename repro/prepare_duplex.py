"""Build a fresh vLLM-Omni overlay without changing the checkout or site-packages."""

import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path

PIN = "925abfd3437c9ddd07f80ee26f891f091f173a60"
PLUGIN = "model_executor/models/fish_realtime/duplex/plugin.py"
PROCESSOR = "model_executor/stage_input_processors/fish_realtime.py"
DEPLOY = "deploy/fish_realtime_duplex_drama3.yaml"


def replace(text, before, after, expected=1, limit=-1):
    if text.count(before) != expected:
        raise ValueError(f"Expected {expected} matches for {before!r}, got {text.count(before)}")
    return text.replace(before, after, limit)


def render_config(text, models):
    # Quote model paths as YAML strings even if the parent contains whitespace.
    for name, count in (("realtime1-mini-thinker", 1), ("realtime1-mini-atd", 1), ("drama-3", 2)):
        text = replace(text, "model: fishaudio/" + name, "model: " + json.dumps(str(models / name)), count)
    for before, after, count in (
        ("cuda_mps: true", "cuda_mps: false", 1),
        ("max_sessions: 32", "max_sessions: 2", 1),
        ("max_num_seqs: 64", "max_num_seqs: 4", 3),
        ("max_num_seqs: 32", "max_num_seqs: 4", 1),
        ("max_num_batched_tokens: 8192", "max_num_batched_tokens: 4096", 1),
        ("max_tokens: 2048", "max_tokens: 512", 1),
    ):
        text = replace(text, before, after, count)
    return replace(text, "max_model_len: 65536", "max_model_len: 16384", expected=2, limit=1)


def modifications(tmp, conditioned):
    route = '        spoken_chunk = "".join(routed.tts_chunks)'
    out = {
        PLUGIN: [
            (
                route,
                '        if self._tts_backend == "drama3":\n'
                '            spoken_chunk = router.spoken_full.strip() if finished else ""\n'
                "        else:\n    " + route,
            ),
            ("atd_timeout_s: float = 0.5", "atd_timeout_s: float = 5.0"),
        ],
        "engine/duplex/session/runner.py": [
            (
                'logger.exception("Duplex session %s failed handling %r: %s", self.session.session_id, item, exc)',
                'logger.exception("Duplex input failure: %s (%s)", type(item).__name__, type(exc).__name__)',
            )
        ],
        "entrypoints/api_server_shared_dir.py": [('("/dev/shm", "/tmp")', f"({str(tmp)!r},)")],
        "config/server_settings.py": [('"/tmp/storage"', repr(str(tmp / "storage")))],
    }
    for name in ("stage_phase_lock", "stage_init_utils"):
        out["engine/" + name + ".py"] = [('lock_dir: str = "/tmp"', "lock_dir: str = " + repr(str(tmp)))]
    if conditioned:
        anchor = '        drama_info: dict[str, Any] = {"text": spoken}'
        out[PROCESSOR] = [
            (
                anchor,
                "        from local_condition import load_voice\n"
                "        info = {**info, **load_voice()}\n" + anchor,
            )
        ]
    return out


def build(source, models, output, conditioned=False):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(source), *args], text=True).strip()

    if git("rev-parse", "HEAD") != PIN or git("status", "--porcelain", "--", "vllm_omni"):
        raise ValueError("Use the pinned clean vLLM-Omni checkout")
    if output.is_relative_to(source) or output.is_relative_to(models):
        raise ValueError("Use a fresh runtime directory outside the model and source trees")
    src = source / "vllm_omni"
    config = render_config((src / DEPLOY).read_text(), models)
    tmp = output / "tmp"
    edits = {}
    for name, pairs in modifications(tmp, conditioned).items():
        text = (src / name).read_text()
        for old, new in pairs:
            text = replace(text, old, new)
        compile(text, name, "exec")
        edits[name] = text
    output.mkdir(mode=0o700, parents=True, exist_ok=False)
    tmp.mkdir(mode=0o700)
    dest = output / "vllm_omni"
    shutil.copytree(src, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    for name, text in edits.items():
        (dest / name).write_text(text)
    if conditioned:
        shutil.copyfile(Path(__file__).with_name("local_condition.py"), output / "local_condition.py")
    (output / "duplex.yaml").write_text(config)
    shutil.copyfile(source / "LICENSE", output / "LICENSE.vllm-omni")
    print(f"Prepared {PIN[:12]}, {len(edits)} patched modules, conditioned={conditioned}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--models", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--conditioned", action="store_true", help="Load your own local conditioning file")
    args = parser.parse_args()
    os.umask(0o077)
    build(args.source.resolve(), args.models.resolve(), args.output.resolve(), args.conditioned)


if __name__ == "__main__":
    main()
