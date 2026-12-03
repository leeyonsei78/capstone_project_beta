"""
Launcher for the paper's blind re-run (Experiment 1), robust to the .env key gotchas.

Why this exists:
  * run_model_raters.py reads OPENAI_API_KEY from the *environment first*; a stale/malformed
    value in the shell blocks the correct key in insurance_agent/.env from ever loading.
  * insurance_agent/.env stores the key as  OPENAI_API_KEY = "sk-proj-..."  (spaces + quotes).
  This launcher parses the key straight from .env and forces it into the environment, then calls
  run_model_raters.main() with pinned, reproducible settings.

Usage (run it yourself in the terminal; the agent's auto-mode classifier blocks large paid runs):
    python paper/eval/review/rerun_blind.py gpt-6-astra 3 2
    python paper/eval/review/rerun_blind.py gpt-5.5-2026-04-23 3 2
    python paper/eval/review/rerun_blind.py qwen14b-16k 3 2 http://localhost:11434/v1
    python paper/eval/review/rerun_blind.py deepseek-r1:8b 3 2 http://localhost:11434/v1

Args:  <model> [reps=3] [workers=2] [base_url]
Output: cases/rater_results/rerun_<model>_<reps>x/<model>.json   (resumable via its _cache)
Re-run the SAME command to resume after an interruption. Paid API: ~$8 for gpt-6-astra x3.
"""
import sys, os, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ENV = os.path.join(REPO, "insurance_agent", ".env")
sys.path.insert(0, HERE)


def parse_env_key(path, name="OPENAI_API_KEY"):
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        for line in f:
            s = line.strip()
            if s.startswith(name):
                rest = s[len(name):].lstrip()
                if rest.startswith("="):
                    v = rest[1:].strip()
                    if len(v) >= 2 and v[0] in "\"'" and v[-1] == v[0]:
                        v = v[1:-1]
                    return v.strip()
    return None


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    model = sys.argv[1]
    reps = sys.argv[2] if len(sys.argv) > 2 else "3"
    workers = sys.argv[3] if len(sys.argv) > 3 else "2"
    # argv[4:] : an optional base_url (if it looks like one) followed by any passthrough
    # flags forwarded verbatim to run_model_raters, e.g. --context, --calibrate, --limit 3.
    rest = list(sys.argv[4:])
    base_url_arg = None
    if rest and (("://" in rest[0]) or ("localhost" in rest[0]) or rest[0].startswith("http")):
        base_url_arg = rest.pop(0)
    extras = rest

    # IMPORTANT: run_model_raters defaults --base-url to local Ollama. For an OpenAI API
    # model we MUST pass the OpenAI endpoint explicitly, or every call 404s on localhost.
    if base_url_arg:
        base_url = base_url_arg
        is_local = ("localhost" in base_url) or ("127.0.0.1" in base_url)
    else:
        base_url = "https://api.openai.com/v1"
        is_local = False
    if not is_local:
        key = parse_env_key(ENV)
        if not key or not key.startswith("sk-"):
            sys.exit(f"Could not parse a valid OPENAI_API_KEY from {ENV}")
        os.environ["OPENAI_API_KEY"] = key  # override any stale shell value
        print(f"key loaded from .env: len={len(key)} prefix={key[:7]}")

    safe = model.replace("/", "-").replace(":", "-")
    out = os.path.join(HERE, "cases", "rater_results", f"rerun_{safe}_{reps}x")
    argv = ["run_model_raters.py", "--models", model, "--reps", reps,
            "--workers", workers, "--max-tokens", "2048", "--out", out,
            "--base-url", base_url]  # always explicit; never fall back to localhost
    argv += extras  # e.g. --context / --calibrate / --limit 3
    sys.argv = argv
    print("launching:", " ".join(argv), "\n")
    import run_model_raters
    run_model_raters.main()
    print(f"\n=== DONE -> {out} ===")


if __name__ == "__main__":
    main()
