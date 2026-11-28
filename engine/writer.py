"""Optional auto-writer: Claude researches the story from its own knowledge and writes research.md, script.json and
storyboard.json following rules/. Needs ANTHROPIC_API_KEY (pip install anthropic). In an agent IDE (Antigravity,
Claude Code, Cursor) you do not need this - the agent itself follows AGENTS.md and writes the same files.
"""
import os, json, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
MODEL = os.environ.get("KAHANI_LLM_MODEL", "claude-opus-5-5")

def _read(p): return open(os.path.join(ROOT, p), encoding="utf-8").read()

def _catalog():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "kahani.py"), "catalog"], capture_output=True, text=True, encoding="utf-8")
    return r.stdout

def system_prompt():
    ex = "videos/03_do_billiyan"
    return "\n\n".join([
        "You write 45-56 second vertical Hindi moral-story Shorts for an Indian audience, rendered by a cut-paper puppet engine.",
        "Follow these house rules exactly.",
        "# rules/STYLE_STUDY.md\n" + _read("rules/STYLE_STUDY.md"),
        "# rules/SCRIPT_RULES.md\n" + _read("rules/SCRIPT_RULES.md"),
        "# rules/STORYBOARD_SPEC.md\n" + _read("rules/STORYBOARD_SPEC.md"),
        "# Asset catalog (only these rigs, sets, props and swap states exist)\n" + _catalog(),
        f"# Worked example: {ex}/script.json\n" + _read(f"{ex}/script.json"),
        f"# Worked example: {ex}/storyboard.json\n" + _read(f"{ex}/storyboard.json"),
    ])

def ask(client, msgs):
    with client.beta.messages.stream(
        model=MODEL, max_tokens=64000, system=system_prompt(), messages=msgs,
        output_config={"effort": "high"},
        betas=["server-side-fallback-2026-07-01"], extra_body={"fallbacks": "default"},
    ) as stream:
        msg = stream.get_final_message()
    if msg.stop_reason == "refusal":
        raise SystemExit("the model declined this request - try rephrasing the story prompt")
    if msg.stop_reason == "max_tokens":
        raise SystemExit("the answer was cut off (max_tokens) - try a shorter story or fewer beats")
    return "".join(b.text for b in msg.content if b.type == "text")

def parse(text):
    out = {}
    for name in ("research.md", "script.json", "storyboard.json"):
        m = re.search(r"===\s*" + re.escape(name) + r"\s*===\s*\n(.*?)(?=\n===\s*[\w.]+\s*===|\Z)", text, re.S)
        if not m: raise ValueError(f"missing section {name}")
        body = m.group(1).strip()
        body = re.sub(r"^```\w*\n|\n```$", "", body).strip()
        out[name] = body
    json.loads(out["script.json"]); json.loads(out["storyboard.json"])
    return out

def write(story, vdir, notes=None):
    try:
        import anthropic
    except ImportError:
        raise SystemExit("pip install anthropic  (or let your agent IDE write the files - see AGENTS.md)")
    client = anthropic.Anthropic()
    task = (f"Story: {story}\n" + (f"Extra notes from the user: {notes}\n" if notes else "") +
            "Write three files for this video. Output EXACTLY three sections and nothing else:\n"
            "=== research.md ===\n(the original story as taught in Indian schools, its accepted moral, 3 candidate twists, the chosen twist and the modern mirror)\n"
            "=== script.json ===\n(valid JSON, same shape as the example)\n"
            "=== storyboard.json ===\n(valid JSON, one beat per caption chunk, only catalog assets)\n")
    msgs = [{"role": "user", "content": task}]
    import checker
    for attempt in range(3):
        text = ask(client, msgs)
        try:
            files = parse(text)
        except Exception as e:
            msgs += [{"role": "assistant", "content": text}, {"role": "user", "content": f"Could not parse your answer ({e}). Send the three sections again, complete."}]
            continue
        for n, body in files.items():
            open(os.path.join(vdir, n), "w", encoding="utf-8").write(body + "\n")
        errs, warns, info = checker.check(vdir)
        print(f"  attempt {attempt + 1}: {info}; {len(errs)} errors, {len(warns)} warnings")
        if not errs: return vdir
        msgs += [{"role": "assistant", "content": text},
                 {"role": "user", "content": "kahani.py check found these errors, fix them and send all three sections again:\n- " + "\n- ".join(errs)}]
    raise SystemExit("writer could not produce a valid script/storyboard - fix by hand, then run `python kahani.py check`")
