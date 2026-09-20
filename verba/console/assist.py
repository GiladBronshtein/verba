"""AI writing assistance for the console.

Every action here produces a *proposal*. Nothing is written to a section until a
person accepts it, and the console always shows the before and after first. That
boundary is deliberate: the model is good at turning captured evidence into
house-style prose, and bad at knowing when the evidence does not support a claim.

The model is reached through the local `claude` CLI in print mode, so it uses the
sign-in already on this machine and needs no API key. If the CLI is missing or
fails, the console says so and the rest of the pipeline carries on unaffected.
"""
from __future__ import annotations

import os
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

DEFAULT_TIMEOUT = 240

HOUSE_RULES = """You are the technical writer for this product's documentation.


Absolute content rules. A build fails on any of these:
- Never use an em dash. Use a colon, a comma, or rewrite the sentence.
- Never put a URL or a route path in body text. Describe navigation by tab name,
  button label and breadcrumb.
- Document only what a user can see in the interface. No HTTP status codes, no
  token internals, no API paths, no developer-facing values.
- Prefer bullets over prose whenever the content is a list of fields, options or
  steps. Prose is for explanation.
- Never name a customer. Write {{ operator.name }} or {{ operator.role }} instead.
- Never invent a fact. If the evidence does not show what something does, write
  the placeholder and say so in your summary. It contains a colon, so it must be
  quoted: `description: "TODO: describe this."`
- Inside a yaml block, any value containing a colon followed by a space must be
  quoted, or the block will not parse.

Section file format. A section is Markdown with YAML front matter:
- Front matter carries id, title, icon, status, last_verified, screens, sources.
- The title never contains a number: numbering is derived elsewhere.
- Body blocks: paragraphs, `- ` bullets, `1. ` steps, `#### ` sub-headings,
  `> [!Label] text` callouts, `![caption](file.png)` figures,
  `[icon:name.png]` inline UI elements, and fenced yaml blocks named
  fields, actions, columns, terms, tabs.
- Never delete a fenced block because it is not in that list. If you meet one
  you do not recognise, leave it exactly as it is.

Example of a fields block:
```fields
- field: Publisher Name
  type: Text
  required: true
  description: Name shown in the publishers list, must be unique
```

Callout labels with styling: Note, Tip, Key Concept, Important, Warning,
Access Scope, Example.

Output rules:
- Return the complete section file and nothing else: no commentary, no code
  fence around the whole document, no preamble.
- Preserve the existing front matter unless the task asks you to change it.
- Preserve every existing `![...](...)` figure line exactly as it is.
"""


# Where the model is reached. The order is: an explicit gateway if one is
# configured, then the Anthropic API if a key is present, then the Claude Code
# CLI, which needs no key at all.
#
# A gateway is set per project or per machine, never defaulted to. An earlier
# version of this file defaulted to one company's LiteLLM proxy, which is
# correct inside that company and wrong everywhere else.
#
# ANTHROPIC_BASE_URL is deliberately NOT consulted. It is set per shell and per
# Claude Code session and can point somewhere the operator did not choose for
# this pipeline. Set VERBA_GATEWAY to be explicit about it.
# A project may pin all of this in content/doc.yaml, which is the durable place
# for it: an organisation that meters model usage centrally needs every run to
# go through its gateway, and an environment variable is set per shell and lost
# the moment somebody opens a new terminal.
#
#   assist:
#     gateway: https://gateway.example.com
#     model: claude-sonnet-5
#     key_helper: ~/.config/gateway-key.sh
def _project_assist(root: Path | str = ".") -> dict:
    try:
        import yaml
        cfg = yaml.safe_load(
            (Path(root) / "content" / "doc.yaml").read_text(encoding="utf-8")) or {}
        return cfg.get("assist") or {}
    except Exception:
        return {}


_CFG = _project_assist(os.environ.get("VERBA_ROOT", "."))

LITELLM_BASE = ""
LITELLM_KEY_HELPER = ""
DEFAULT_MODEL = "claude-sonnet-5"


def reconfigure(root: Path | str = ".") -> dict:
    """Re-read assist: from this project's doc.yaml.

    These were once read once, at import. The console can be pointed at a
    different document while it runs, and a module read at import keeps the
    gateway, the model and the key helper of whichever project happened to be
    loaded first. An organisation that meters model usage centrally then has
    one document quietly billing through another's gateway.

    Environment variables still win, because they are the deliberate override.
    """
    global _CFG, LITELLM_BASE, LITELLM_KEY_HELPER, DEFAULT_MODEL
    _CFG = _project_assist(root)
    LITELLM_BASE = (os.environ.get("VERBA_GATEWAY")
                    or os.environ.get("VERBA_LITELLM_BASE")
                    or _CFG.get("gateway") or "").rstrip("/")
    LITELLM_KEY_HELPER = (os.environ.get("VERBA_KEY_HELPER")
                          or _CFG.get("key_helper") or "")
    DEFAULT_MODEL = (os.environ.get("VERBA_MODEL")
                     or _CFG.get("model") or "claude-sonnet-5")
    return _CFG


reconfigure(os.environ.get("VERBA_ROOT", "."))


@dataclass
class AssistResult:
    ok: bool
    output: str = ""
    error: str = ""
    task: str = ""
    backend: str = ""


# The key a person pasted into the console, kept in the OS keychain and never
# in a file, a log or this repository. Same mechanism the crawl passwords use.
KEYCHAIN_SERVICE = "verba-api-key"

# Offered as a list so nobody has to know an id by heart. Free text still works,
# because a list in a released tool is out of date the week after it ships.
KNOWN_MODELS = [
    {"id": "claude-sonnet-5", "label": "Claude Sonnet 5",
     "why": "The default. Fast, and good at following house rules."},
    {"id": "claude-opus-5", "label": "Claude Opus 5",
     "why": "Slower and stronger. Worth it for a first draft of a hard section."},
    {"id": "claude-haiku-4-5-20251001", "label": "Claude Haiku 4.5",
     "why": "Quickest and cheapest. Fine for filling in short descriptions."},
]


def gateway_models(timeout: int = 12) -> list[str]:
    """What the configured gateway actually offers.

    A hardcoded list of three Claude models is a guess about somebody else's
    proxy. A gateway knows what it is carrying and will say so, and the models
    it carries are not all Claude: this one answers with GPT variants too, and
    they work, because the proxy translates the Anthropic Messages API on the
    model's behalf.
    """
    if not LITELLM_BASE:
        return []
    key = gateway_key()
    if not key:
        return []
    import json
    import urllib.request
    for path in ("/v1/models", "/models"):
        try:
            req = urllib.request.Request(
                LITELLM_BASE + path, headers={"Authorization": f"Bearer {key}"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = json.loads(r.read())
            found = sorted({str(m.get("id")) for m in data.get("data", [])
                            if m.get("id")})
            if found:
                return found
        except Exception:
            continue
    return []


def stored_api_key() -> str | None:
    import subprocess
    r = subprocess.run(["security", "find-generic-password",
                        "-s", KEYCHAIN_SERVICE, "-w"],
                       capture_output=True, text=True)
    return (r.stdout.strip() or None) if r.returncode == 0 else None


def set_api_key(key: str) -> bool:
    """Save, or clear when given nothing."""
    import subprocess
    if not key.strip():
        subprocess.run(["security", "delete-generic-password",
                        "-s", KEYCHAIN_SERVICE], capture_output=True)
        return True
    r = subprocess.run(["security", "add-generic-password", "-U",
                        "-s", KEYCHAIN_SERVICE, "-a", "verba", "-w", key.strip()],
                       capture_output=True, text=True)
    return r.returncode == 0


def gateway_key() -> str | None:
    """The gateway key, printed on demand by a helper script.

    Never written to the repository and never logged. The helper is usually a
    one-line script that reads the key out of the OS keychain.
    """
    direct = os.environ.get("VERBA_LITELLM_KEY") or os.environ.get("LITELLM_API_KEY")
    if direct:
        return direct
    # `~` is how a path to a helper is written in a config file by hand, and
    # Path does not expand it on its own, so a perfectly correct setting
    # resolves to a file that does not exist.
    helper = Path(LITELLM_KEY_HELPER).expanduser() if LITELLM_KEY_HELPER else Path("")
    if not helper.exists():
        return None
    try:
        proc = subprocess.run(["bash", str(helper)], capture_output=True,
                              text=True, timeout=15)
    except Exception:
        return None
    key = (proc.stdout or "").strip()
    return key or None


def backends() -> list[dict]:
    """What the console can reach, in preference order.

    The gateway comes first: it is the sanctioned route for Claude access here,
    and unlike the CLI it also works when the console is launched from inside
    another Claude Code session, where a nested CLI invocation blocks.
    """
    out = []

    try:
        import anthropic  # noqa: F401
        sdk = True
    except ImportError:
        sdk = False

    key = gateway_key()
    host = LITELLM_BASE.replace("https://", "").replace("http://", "")
    if not sdk:
        note = "the anthropic package is not installed"
        ready = False
    elif not key:
        note = (f"no key. The helper {LITELLM_KEY_HELPER} returned nothing: check the "
                f"keychain entry 'rise-ai-hub-gateway', or set VERBA_LITELLM_KEY.")
        ready = False
    else:
        note = f"{host}, key from the keychain, model {DEFAULT_MODEL}"
        ready = True
    if LITELLM_BASE:
        out.append({"id": "litellm", "label": "Your organisation's AI service",
                    "ready": ready, "note": note})

    key = os.environ.get("ANTHROPIC_API_KEY") or stored_api_key()
    if sdk:
        out.append({
            "id": "api", "label": "Your own Claude key",
            "ready": bool(key),
            "note": ("saved on this machine, in the login keychain" if key
                     else "no key saved yet")})

    exe = os.environ.get("VERBA_CLAUDE", "claude")
    path = shutil.which(exe)
    nested = inside_claude_code()
    if not path:
        note, ready = (f"{exe!r} not found. Install Claude Code or set "
                       f"VERBA_CLAUDE."), False
    elif nested:
        # Knowing this in advance matters more than it looks. Without it the
        # call is still made, blocks, and is only abandoned when the timeout
        # expires: an unattended run then spends four minutes per section
        # discovering the same thing over and over, and looks like a hang.
        note, ready = ("this console was started from inside another Claude Code "
                       "session, where a nested call cannot return. Start it from "
                       "an ordinary terminal, or use the gateway."), False
    else:
        note, ready = (f"{path}. Works from an ordinary terminal."), True
    out.append({"id": "cli", "label": "Claude Code CLI",
                "ready": ready, "note": note})
    return out


def inside_claude_code() -> bool:
    """Is this process running inside a Claude Code session?

    The CLI cannot be invoked from within one: the nested call waits for a
    session that is itself waiting for this one.
    """
    return bool(os.environ.get("CLAUDECODE")
                or os.environ.get("CLAUDE_CODE_ENTRYPOINT")
                or os.environ.get("CLAUDE_AGENT_SDK_VERSION"))


def available() -> tuple[bool, str]:
    ready = [b for b in backends() if b["ready"]]
    if not ready:
        return False, ("the writer has no way to reach a model yet. Add a Claude "
                       "key under Set up, The writer.")
    return True, ready[0]["id"]


# Extended thinking is counted inside max_tokens. At 8000 this model could
# spend the entire budget reasoning and return a reply whose only content block
# was `thinking`, with no text at all: a successful call, an empty answer, and
# every downstream check then failing for an invented reason.
MAX_TOKENS = 16000
MAX_TOKENS_RETRY = 32000


def _text_of(msg) -> str:
    return "".join(b.text for b in msg.content
                   if getattr(b, "type", "") == "text")


def _call_messages(client, system: str, prompt: str, backend: str) -> AssistResult:
    budget = MAX_TOKENS
    for attempt in (1, 2):
        msg = client.messages.create(
            model=DEFAULT_MODEL, max_tokens=budget, system=system,
            messages=[{"role": "user", "content": prompt}])
        text = _text_of(msg).strip()
        stop = getattr(msg, "stop_reason", "")

        if text and stop != "max_tokens":
            return AssistResult(True, output=text, backend=backend)

        if attempt == 1:
            # Ran out of room. Thinking is charged against the same budget, so
            # a section with a lot of evidence can exhaust it before writing a
            # word. Once more with room to finish.
            budget = MAX_TOKENS_RETRY
            continue

        thought = sum(1 for b in msg.content if getattr(b, "type", "") == "thinking")
        if not text:
            return AssistResult(False, backend=backend, error=(
                f"the model returned no text. It stopped because {stop!r} after "
                f"{msg.usage.output_tokens} token(s)"
                + (", all of it thinking" if thought else "")
                + f", even with {budget} to work in. The section may be too "
                  f"large to rewrite in one piece."))
        return AssistResult(False, backend=backend, error=(
            f"the model ran out of room after {msg.usage.output_tokens} token(s) "
            f"and its answer is cut off, so it was not used."))
    return AssistResult(False, backend=backend, error="no answer")


def _run_litellm(prompt: str, system: str, timeout: int) -> AssistResult:
    import anthropic
    key = gateway_key()
    if not key:
        return AssistResult(False, backend="litellm",
                            error="the Rise AI Hub key could not be read")
    client = anthropic.Anthropic(base_url=LITELLM_BASE, api_key=key, timeout=timeout)
    return _call_messages(client, system, prompt, "litellm")


def _run_api(prompt: str, system: str, timeout: int) -> AssistResult:
    import anthropic
    key = os.environ.get("ANTHROPIC_API_KEY") or stored_api_key()
    client = anthropic.Anthropic(api_key=key, timeout=timeout) if key \
        else anthropic.Anthropic(timeout=timeout)
    return _call_messages(client, system, prompt, "api")


def _run_cli(prompt: str, system: str, timeout: int) -> AssistResult:
    path = shutil.which(os.environ.get("VERBA_CLAUDE", "claude"))
    proc = subprocess.run(
        [path, "-p", "--output-format", "text", "--append-system-prompt", system],
        input=prompt, capture_output=True, text=True, timeout=timeout,
        # a neutral working directory: the assistant reasons from the prompt, not
        # from whatever happens to be in the project folder
        cwd=str(Path.home()))
    if proc.returncode != 0:
        return AssistResult(False, backend="cli",
                            error=(proc.stderr or proc.stdout or "no output")[:600])
    return AssistResult(True, output=proc.stdout.strip(), backend="cli")


def house_rules(root: Path | str = ".") -> str:
    """The writing rules, with this product's description in front of them.

    The rules are about craft and are the same everywhere. What the product is,
    what its words mean and which of two readings is right are things only the
    project can say, and they come from content/system.md. Putting the
    description first matters: it is the part the model should weigh most
    heavily, and the part it has no other way of knowing.
    """
    from ..system import System
    # A project may replace the writing rules entirely. The built-in set is one
    # house's, and a tool that documents anybody's product cannot also insist on
    # one company's punctuation: a team that documents route paths on purpose,
    # or writes in a different register, had no way to say so and watched the
    # writer undo them every pass.
    own = Path(root) / "content" / "house.md"
    rules = HOUSE_RULES
    if own.exists():
        text = own.read_text(encoding="utf-8").strip()
        if text:
            rules = text
    return f"{System.load(root).prompt_block()}\n\n---\n\n{rules}"


def house_rules_path(root: Path | str = ".") -> Path:
    return Path(root) / "content" / "house.md"


def house_rules_are_custom(root: Path | str = ".") -> bool:
    p = house_rules_path(root)
    return p.exists() and bool(p.read_text(encoding="utf-8").strip())


# The meter. Set for the length of a run by whoever starts one; None means
# nobody is counting, which is the right default for a single command a person
# typed and the wrong one for a loop.
_BUDGET = None


def metering(budget):
    """Count every model call for the length of a run."""
    global _BUDGET
    _BUDGET = budget
    return budget


def meter():
    return _BUDGET


def run_model(prompt: str, system: str | None = None,
              timeout: int = DEFAULT_TIMEOUT, log=None,
              backend: str | None = None,
              root: Path | str = ".", task: str = "ask",
              images: int = 0) -> AssistResult:
    # None, not HOUSE_RULES, because the default has to be read from the
    # project at call time: a module-level default would bake in whichever
    # product happened to be loaded when this module was imported.
    system = house_rules(root) if system is None else system
    if _BUDGET is not None:
        from ..budget import OverBudget
        try:
            _BUDGET.check(task)
        except OverBudget as e:
            return AssistResult(False, error=str(e), task=task)
    ready = [b for b in backends() if b["ready"]]
    if not ready:
        return AssistResult(False, error=available()[1])
    chosen = backend or ready[0]["id"]
    if log:
        label = next((b["label"] for b in ready if b["id"] == chosen), chosen)
        log(f"asking {label}, up to {timeout}s ...")
    def spent(res):
        if _BUDGET is not None:
            _BUDGET.spend(task, prompt, res.output or "", images)
        return res

    try:
        if chosen == "litellm":
            return spent(_run_litellm(prompt, system, timeout))
        if chosen == "api":
            return spent(_run_api(prompt, system, timeout))
        if inside_claude_code():
            return AssistResult(
                False, backend="cli",
                error="the Claude Code CLI cannot be called from inside a Claude "
                      "Code session. Start the console from an ordinary terminal, "
                      "or configure a gateway under assist: in content/doc.yaml.")
        return spent(_run_cli(prompt, system, timeout))
    except subprocess.TimeoutExpired:
        return AssistResult(False, backend=chosen, error=(
            f"no answer within {timeout}s. If the console was started from inside "
            f"another Claude Code session, the nested CLI call blocks: run the console "
            f"from a normal terminal, or set ANTHROPIC_API_KEY to use the API instead."))
    except Exception as e:
        return AssistResult(False, backend=chosen, error=f"{type(e).__name__}: {e}")


# ---------------------------------------------------------------- context


def _evidence(project, section, inventory: dict, drift: list) -> str:
    """Everything the model is allowed to reason from, and nothing else."""
    parts = []
    node = next((n for n in project.nodes if n.id == section.id), None)
    parts.append(f"Section id: {section.id}")
    parts.append(f"Number in the document: {node.number if node else 'unknown'}")
    parts.append(f"Title: {section.title}")
    if section.screens:
        parts.append(f"Screens it documents: {', '.join(section.screens)}")

    if inventory:
        parts.append("\nWhat the last crawl actually read off those screens:")
        for screen_id, rec in inventory.items():
            parts.append(f"  screen {screen_id} at {rec.get('url','unknown address')}")
            for kind, values in (rec.get("elements") or {}).items():
                if values:
                    parts.append(f"    {kind}: {' | '.join(values)}")
        parts.append(
            "\nEntity names above are already masked placeholders such as "
            "'Test Publisher 1'. Treat them as the real labels.")
    else:
        parts.append("\nNo crawl evidence is available for this section.")

    if drift:
        parts.append("\nDifferences the crawl found against the current text:")
        for c in drift:
            parts.append(f"  - {c.get('line', '')}")
    return "\n".join(parts)


def _lint_notes(findings) -> str:
    if not findings:
        return "No rule findings are open on this section."
    return "Open rule findings on this section:\n" + "\n".join(
        f"  - {f.get('rule')} ({f.get('level')}): {f.get('message')} {f.get('detail','')}"
        for f in findings)


# ---------------------------------------------------------------- tasks

TASKS = {
    "polish": "Rewrite to house style",
    "reconcile": "Apply the crawl differences",
    "fill_todos": "Write the missing descriptions",
    "draft": "Draft this section from the crawl",
    "review": "Review and report, do not rewrite",
}
# Deliberately not in TASKS, which is the menu the console offers a person.
# `settle` needs two rival versions of one section to mean anything, and the
# loop is the only thing that ever has them.


LOOK_SYSTEM = """You are checking a screenshot that is about to be published in
product documentation. The one thing that must never appear is a real customer's
name: a real company, a real person, a real email address or a real domain.

Placeholders are fine and expected. Anything that reads as obviously invented
for documentation is a placeholder: Test Publisher 1, Example Account, Acme,
Contoso, Northwind, user1@example.com, and identifiers that are clearly padded
with zeros.

The product's own name, the vendor's own name, and the names of well known
platforms that are simply features of the interface are NOT customer names.
They belong there.

Answer in exactly this shape and nothing else:

CLEAN
or
NAMES: the exact strings you saw, comma separated

Say NAMES only for something you can actually read in the picture. Do not guess
from the layout, and do not report a name you merely suspect."""


def forbidden_names(root: Path | str = ".") -> list[str]:
    """The exact strings that must never appear in a shipped picture.

    Two sources, both already known to this system and neither of them a guess:
    every real value the crawler has ever replaced, which is what the masking
    map is, and the operator name each edition writes into its own text, which
    is the customer a neutral edition must not name.

    Handing these over turns "does this look like a real customer name?", which
    a model will answer differently on different days, into "is any of these
    strings in the picture?", which it will not.
    """
    root = Path(root)
    names: set[str] = set()
    try:
        import json
        mp = json.loads((root / "content" / "masking-map.json")
                        .read_text(encoding="utf-8")).get("map", {})
        for key in mp:
            # keys look like "column:account Northwind Trading"
            value = key.split(" ", 1)[1] if " " in key else key
            if len(value) > 2:
                names.add(value.strip())
    except Exception:
        pass
    try:
        import yaml
        for prof in sorted((root / "content" / "profiles").glob("*.yaml")):
            data = yaml.safe_load(prof.read_text(encoding="utf-8")) or {}
            op = ((data.get("vars") or {}).get("operator") or {})
            for key in ("name", "possessive"):
                v = str(op.get(key, "")).strip()
                if v and len(v) > 2 and not v.lower().startswith("your "):
                    names.add(v)
    except Exception:
        pass
    return sorted(names)


def look(image: Path | str, product: str = "", vendor: str = "",
         forbid: list[str] | None = None, timeout: int = 90) -> AssistResult:
    """Ask the model what a picture shows.

    Masking runs in the browser before the shutter and cannot help a picture
    that arrived some other way. For those, the only check that means anything
    is somebody looking, and a model that can see is somebody who can look at
    forty of them without getting bored on the eleventh.

    Its verdict is recorded as the model's, not as proof of masking, because it
    can be wrong and the difference matters.
    """
    import base64

    path = Path(image)
    if not path.exists():
        return AssistResult(False, error=f"no picture at {path}")
    kind = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
    known = ""
    if product or vendor:
        known = (f"\n\nThe product is {product or 'this product'}"
                 f"{f', made by {vendor}' if vendor else ''}. Its own name and "
                 f"its vendor's name are not customer names.")
    if forbid:
        # The decisive part. Asking a model to judge what looks like a real
        # customer name gets a different answer on different days: this exact
        # picture was called clean under one wording and flagged under another.
        # A list of strings to look for is a question with one answer.
        known += ("\n\nThese exact strings must NEVER appear in a published "
                  "picture. If you can read any of them, report it:\n"
                  + "\n".join(f"  {n}" for n in forbid[:80]))
    content = [
        {"type": "image", "source": {"type": "base64", "media_type": kind,
                                     "data": base64.standard_b64encode(
                                         path.read_bytes()).decode()}},
        {"type": "text", "text": "Check this screenshot." + known},
    ]

    ok_, why = available()
    if not ok_:
        return AssistResult(False, error=why)
    try:
        import anthropic
    except ImportError:
        return AssistResult(False, error="the anthropic package is not installed")

    if LITELLM_BASE and gateway_key():
        client = anthropic.Anthropic(base_url=LITELLM_BASE, api_key=gateway_key(),
                                     timeout=timeout)
        backend = "litellm"
    else:
        key = os.environ.get("ANTHROPIC_API_KEY") or stored_api_key()
        if not key:
            # The CLI cannot be handed an image on stdin, so looking is the one
            # thing that genuinely needs a key rather than a local Claude Code.
            return AssistResult(False, error=(
                "looking at a picture needs a key. The Claude Code CLI cannot "
                "be given an image, so add a key under Set up, The writer."))
        client = anthropic.Anthropic(api_key=key, timeout=timeout)
        backend = "api"

    if _BUDGET is not None:
        from ..budget import OverBudget
        try:
            _BUDGET.check("look at a picture")
        except OverBudget as e:
            return AssistResult(False, error=str(e), backend=backend)
    try:
        msg = client.messages.create(
            model=DEFAULT_MODEL, max_tokens=400, system=LOOK_SYSTEM,
            messages=[{"role": "user", "content": content}])
        out = _text_of(msg).strip()
        if _BUDGET is not None:
            _BUDGET.spend("look at a picture", LOOK_SYSTEM, out, images=1)
        return AssistResult(True, output=out, backend=backend)
    except Exception as e:
        return AssistResult(False, error=str(e)[:300], backend=backend)


def read_verdict(text: str) -> tuple[bool, list[str]]:
    """(clean, names). Anything unparseable is treated as not clean."""
    body = (text or "").strip()
    if not body:
        return False, []
    first = body.splitlines()[0].strip()
    if first.upper().startswith("CLEAN"):
        return True, []
    if ":" in first:
        found = [n.strip(" .'\"") for n in first.split(":", 1)[1].split(",")]
        return False, [n for n in found if n]
    return False, []


DECIDE_SYSTEM = """You are the editor of a product's documentation, deciding what
to do about a finding that no automatic step could clear.

You get the finding, and the sections involved with their figures. Choose ONE
action and give one sentence of reasoning. Answer in exactly this shape:

ACTION: drop_figure
SECTION: the.section.id
FILE: the-file.png
WHY: one sentence

or

ACTION: repoint
SECTION: the.section.id
FILE: the-file-to-replace.png
TO: a-file-from-the-available-list.png
WHY: one sentence

or

ACTION: accept
FILE: the-file.png
WHY: one sentence

or

ACTION: stop_capturing
FILE: the-file.png
WHY: one sentence

or

ACTION: none
WHY: one sentence saying what a person has to decide and why you cannot

What the actions mean:

drop_figure removes one figure from one section. The text stays. Use it when a
figure does not illustrate the section it sits in, when two sections show the
same picture and only one of them is about it, or when a picture cannot be
published and cannot be replaced.

repoint swaps one figure for a different picture that is already captured. Use
it when the section should have a figure and one of the available pictures is
of the right thing. Prefer this to dropping: a section with the right picture
is better documentation than a section with none.

accept records that the picture is fine after all. Use it only for a false
alarm, never to make a finding go away.

stop_capturing takes a picture out of the crawl. Use it for a picture the crawl
produces that no section shows and none should: a crop of an icon, a detail
photographed for a section that was rewritten, a leftover from a screen
definition somebody has moved on from. The file stays; the crawl stops making
it again, and the document is not touched. Do not use it on a picture a section
ought to show. That is repoint.

none is for a decision that genuinely belongs to a person. Before you choose it,
check that none of the four above fit: a finding handed to a person who then has
no more information than you did is a finding nobody will ever close.

Rules you are held to:

A picture showing a real customer's name cannot be published in an edition that
names no customer. If it cannot be re-photographed, it has to come out: a
missing figure is a smaller loss than one customer's account appearing in
another customer's manual.

Prefer the section the picture is actually about. A screenshot of a whole
dashboard belongs in the section about the dashboard, not in the one about the
sidebar down its left side.

Never drop the only figure a section has if the picture genuinely illustrates
it and nothing is wrong with it."""


MATCH_SYSTEM = """You are checking that a screenshot in a product manual shows
what the surrounding section says it shows.

You get the section's number, its title, the first of its text, and the caption
under the picture. Then you get the picture.

Answer in exactly this shape:

MATCHES
or
WRONG: one sentence naming what the picture actually shows

Judge the subject of the picture, not its quality. A picture of the accounts
list under a section about the accounts list matches, even if the section also
mentions other things. A picture of a completely different area of the product
does not, however good the picture is.

Be careful with sections about navigation or layout: a section about a sidebar
or about the general shape of the interface is legitimately illustrated by a
screenshot of any page that shows the sidebar. Do not call that wrong.

Say WRONG only when the picture is plainly about a different part of the
product from the one the section describes."""


def matches_section(image: Path | str, number: str, title: str, text: str,
                    caption: str = "", timeout: int = 90) -> AssistResult:
    """Does this picture show what the section says it shows?

    The system checks that a picture came from a capture, and that it carries no
    forbidden name. It never checked the one thing a reader notices first, which
    is whether the picture is of the thing being described. A chapter called
    Dashboard Overview illustrated by the demand partners list passes every
    other rule in here.
    """
    import base64

    path = Path(image)
    if not path.exists():
        return AssistResult(False, error=f"no picture at {path}")
    kind = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
    brief = (f"Section {number}: {title}\n"
             f"Caption under the picture: {caption or '(none)'}\n"
             f"What the section says: {(text or '').strip()[:600]}")

    ok_, why = available()
    if not ok_:
        return AssistResult(False, error=why)
    try:
        import anthropic
    except ImportError:
        return AssistResult(False, error="the anthropic package is not installed")

    if LITELLM_BASE and gateway_key():
        client = anthropic.Anthropic(base_url=LITELLM_BASE, api_key=gateway_key(),
                                     timeout=timeout)
        backend = "litellm"
    else:
        key = os.environ.get("ANTHROPIC_API_KEY") or stored_api_key()
        if not key:
            return AssistResult(False, error=(
                "looking at a picture needs a key. Add one under Set up, "
                "The writer."))
        client = anthropic.Anthropic(api_key=key, timeout=timeout)
        backend = "api"

    try:
        if _BUDGET is not None:
            from ..budget import OverBudget
            try:
                _BUDGET.check("does the picture match")
            except OverBudget as e:
                return AssistResult(False, error=str(e), backend=backend)
        msg = client.messages.create(
            model=DEFAULT_MODEL, max_tokens=300, system=MATCH_SYSTEM,
            messages=[{"role": "user", "content": [
                {"type": "text", "text": brief},
                {"type": "image", "source": {
                    "type": "base64", "media_type": kind,
                    "data": base64.standard_b64encode(path.read_bytes()).decode()}},
            ]}])
        out = _text_of(msg).strip()
        if _BUDGET is not None:
            _BUDGET.spend("does the picture match", brief, out, images=1)
        return AssistResult(True, output=out, backend=backend)
    except Exception as e:
        return AssistResult(False, error=str(e)[:300], backend=backend)


def read_match(text: str) -> tuple[bool | None, str]:
    """MATCHES, WRONG, or no answer at all.

    None is the third case, and it is not the same as MATCHES. Unparseable is
    not an accusation, so it must not report the picture as wrong. But reading
    it as a match wrote a clean verdict nobody had given, and a clean verdict
    silences the rule and marks the picture checked. A model that answers in a
    shape this function does not recognise, which is what a model change looks
    like, would pass every picture in the document in one run and leave nothing
    behind to say so. Saying nothing leaves the picture unchecked, which is the
    honest record and keeps it on the list.
    """
    first = (text or "").strip().splitlines()[0] if (text or "").strip() else ""
    if first.upper().startswith("MATCHES"):
        return True, ""
    if first.upper().startswith("WRONG"):
        return False, first.split(":", 1)[1].strip() if ":" in first else first
    return None, first[:120]


def decide(finding: dict, sections: list[dict], edition: str = "",
           candidates: list[dict] | None = None,
           timeout: int = 90) -> AssistResult:
    """Ask for a decision on a finding nothing mechanical could settle."""
    lines = [f"Edition being built: {edition or 'the default one'}", "",
             f"Finding: {finding.get('rule', '')} {finding.get('message', '')}",
             f"Detail: {finding.get('detail', '')}", ""]
    for s in sections:
        lines.append(f"Section {s['id']}  —  {s.get('title', '')}")
        for fig in s.get("figures", []):
            lines.append(f"    figure: {fig}")
        body = (s.get("body") or "").strip()
        if body:
            lines.append("    text: " + body[:400].replace("\n", " "))
        lines.append("")

    if candidates:
        lines.append("Pictures already captured that you may repoint to:")
        for c in candidates:
            lines.append(f"    {c['file']}  —  {c.get('shows', '')}")
        lines.append("")

    ok_, why = available()
    if not ok_:
        return AssistResult(False, error=why)
    return run_model("\n".join(lines), system=DECIDE_SYSTEM, timeout=timeout)


def read_decision(text: str) -> dict:
    out = {"action": "none", "section": "", "file": "", "to": "", "why": ""}
    for line in (text or "").splitlines():
        if ":" not in line:
            continue
        key, _, value = line.partition(":")
        key = key.strip().lower()
        if key in out:
            out[key] = value.strip()
    if out["action"] not in ("drop_figure", "repoint", "accept",
                            "stop_capturing", "none"):
        out["action"] = "none"
    return out


def build_prompt(task: str, project, section, inventory, drift, findings,
                 notes: str = "") -> str:
    evidence = _evidence(project, section, inventory, drift)
    current = section.to_markdown()
    lint = _lint_notes(findings)

    if task == "settle":
        # The one task where `notes` is not a note. Two steps have been
        # overwriting each other's answer, so both answers have to be in front
        # of the model at once, and the second of them arrives here.
        return (
            "Two automatic steps disagree about this section and have been "
            "overwriting each other. Decide what it should say.\n\n"
            "The crawl evidence is the authority. Where the two versions "
            "differ, keep whatever the evidence bears out. Where the evidence "
            "is silent, keep the version that claims less. Do not include both "
            "readings, do not split the difference, do not mention that there "
            "was a disagreement, and do not remove figures.\n\n"
            f"=== EVIDENCE ===\n{evidence}\n\n{lint}\n\n"
            f"=== VERSION A, the one in the document now ===\n{current}\n\n"
            "=== VERSION B, the one it keeps being changed back to ===\n"
            f"{notes}\n\n"
            "Return the complete section file you have decided on, and "
            "nothing else.")

    if notes:
        evidence += f"\n\n{notes}"

    if task == "polish":
        instruction = (
            "Rewrite the section below so it follows the house rules. Fix any rule "
            "finding listed. Convert list-like prose into bullets or into a fields, "
            "actions or columns block where that fits. Do not add any fact that is "
            "not already in the text or in the evidence. Do not remove figures.")
    elif task == "reconcile":
        instruction = (
            "Update the section so it matches the crawl evidence. Apply the listed "
            "differences: rename what was renamed, add what is new, remove what is "
            "gone. For anything newly added, write a description only if the "
            "evidence supports one, otherwise write 'TODO: describe this.'")
    elif task == "fill_todos":
        instruction = (
            "Replace every description that currently reads 'TODO: describe this.' "
            "with a real description, using the crawl evidence and the surrounding "
            "context. If the evidence does not tell you what an item does, leave the "
            "TODO exactly as it is rather than guessing.")
    elif task == "draft":
        instruction = (
            "Write this section from the crawl evidence. Cover what the screen shows: "
            "its controls, its table columns or form fields, and what a user does "
            "there. Keep the existing front matter and any existing figure lines. "
            "Where the evidence does not support an explanation, write "
            "'TODO: describe this.'")
    elif task == "review":
        return (
            "Review this documentation section against the house rules and the crawl "
            "evidence. Report only: anything factually contradicted by the evidence, "
            "anything the screen shows that the section omits, rule violations, and "
            "unclear wording. Be specific and brief, as a short bulleted list. Do NOT "
            "rewrite the section and do NOT output a section file.\n\n"
            f"=== EVIDENCE ===\n{evidence}\n\n=== {lint} ===\n\n"
            f"=== CURRENT SECTION ===\n{current}\n")
    else:
        raise ValueError(f"unknown assist task {task!r}")

    return (f"{instruction}\n\n=== EVIDENCE ===\n{evidence}\n\n{lint}\n\n"
            f"=== CURRENT SECTION FILE ===\n{current}\n\n"
            f"Return the complete updated section file and nothing else.")


def clean_output(text: str) -> str:
    """Strip a wrapping code fence if the model added one."""
    t = text.strip()
    if t.startswith("```"):
        lines = t.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        t = "\n".join(lines)
    return t.strip() + "\n"
