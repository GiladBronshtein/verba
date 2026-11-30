#!/usr/bin/env python3
"""Piloo studio command line. One tool for every step.

Run it either way:
    blender -b -P tools/piloo.py -- <command> [args]     (the Blender you downloaded)
    python tools/piloo.py <command> [args]               (after `pip install bpy`)

Commands
    ideas                      list unused ideas from the backlog
    check  <episode.py|id>     is this episode's theme new? (compares with the registry)
    new    <slug>              create episodes/eNNN_<slug>/ from the template
    lint   <id>                build every shot, check all brand and story rules
    board  <id> [--shots a,b]  one still per shot -> out/board/, plus a contact sheet
    render <id> [--quality preview|final] [--shots a,b]   all frames (resumes)
    audio  <id>                sound effects + music -> out/audio.wav
    assemble <id> [--quality]  frames + audio -> out/<id>_<quality>.mp4, runs the flash check
    thumb  <id>                thumbnail 1280x720 -> out/thumbnail.png
    package <id>               final upload folder (refuses without a signed review)
    sheet                      Piloo model sheet -> brand/assets/model-sheet/
    props                      prop sheet        -> brand/assets/prop-sheet/
    brand                      avatar, banner, watermark, logo renders -> brand/assets/
    status                     the registry, as a table
"""
import argparse
import glob
import importlib.util
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
EPISODES = os.path.join(ROOT, "episodes")
REGISTRY = os.path.join(EPISODES, "registry.json")
BACKLOG = os.path.join(EPISODES, "backlog.json")
STOP = set("a an the to of and in on for with his her its is it up at into from that who wants want "
           "piloo by be as back again".split())


def say(*a):
    print("[piloo]", *a, flush=True)


def load_json(path, default):
    if not os.path.exists(path):
        return default
    with open(path) as fh:
        return json.load(fh)


def find_episode(key):
    if os.path.isfile(key):
        return os.path.dirname(os.path.abspath(key))
    hits = sorted(glob.glob(os.path.join(EPISODES, f"{key}*"))) or sorted(glob.glob(os.path.join(EPISODES, f"*{key}*")))
    hits = [h for h in hits if os.path.isdir(h)]
    if len(hits) != 1:
        sys.exit(f"cannot find one episode for '{key}' (found {len(hits)})")
    return hits[0]


def load_episode(key):
    from studio.episode import Episode
    folder = find_episode(key)
    spec = importlib.util.spec_from_file_location("piloo_episode", os.path.join(folder, "episode.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    ep = Episode(mod.META, folder)
    mod.build(ep)
    return ep


# ------------------------------------------------------------- uniqueness

def words(text):
    return {w.strip(".,!?'\"").lower() for w in text.split()} - STOP - {""}


def clashes(meta, registry):
    """Why this episode would repeat an earlier one. Empty list = it is new."""
    out = []
    mine = words(meta.get("goal", ""))
    for e in registry:
        if e["id"] == meta.get("id"):
            continue
        tag = f"{e['id']} ({e['title']})"
        if e["goal_object"].lower() == meta.get("goal_object", "").lower():
            out.append(f"goal object '{meta['goal_object']}' was used in {tag}")
        if e["concept"].lower() == meta.get("concept", "").lower():
            out.append(f"concept '{meta['concept']}' was taught in {tag}")
        if e["title"].lower() == meta.get("title", "").lower():
            out.append(f"title is the same as {tag}")
        theirs = words(e["goal"])
        if mine and theirs and len(mine & theirs) / len(mine | theirs) >= 0.5:
            out.append(f"goal reads like {tag}: '{e['goal']}'")
    recent = [e for e in registry if e["id"] < meta.get("id", "e999")][-2:]
    if any(e["skill"] == meta.get("skill") for e in recent):
        out.append(f"skill '{meta.get('skill')}' was the lesson in one of the last two episodes; pick another")
    return out


def cmd_ideas(args):
    reg = load_json(REGISTRY, [])
    for idea in load_json(BACKLOG, []):
        probe = dict(idea, id="e999")
        if not [c for c in clashes(probe, reg) if "skill" not in c]:
            print(f"- {idea['title']}: {idea['goal']}  [{idea['concept']} / {idea['skill']}]")


def cmd_check(args):
    ep = load_episode(args.episode)
    problems = clashes(ep.meta, load_json(REGISTRY, []))
    for p in problems:
        say("REPEAT:", p)
    say("theme is new" if not problems else "theme repeats an earlier episode; change it")
    return 1 if problems else 0


def cmd_status(args):
    for e in load_json(REGISTRY, []):
        print(f"{e['id']}  {e.get('status', '?'):10s} {e['title']:34s} {e['goal_object']:12s} {e['concept']:22s} {e['skill']}")


def cmd_new(args):
    reg = load_json(REGISTRY, [])
    used = [int(os.path.basename(d)[1:4]) for d in glob.glob(os.path.join(EPISODES, "e[0-9][0-9][0-9]_*"))]
    num = max(used + [int(e["id"][1:]) for e in reg] + [0]) + 1
    eid = f"e{num:03d}"
    folder = os.path.join(EPISODES, f"{eid}_{args.slug}")
    os.makedirs(folder)
    with open(os.path.join(EPISODES, "_template", "episode.py")) as fh:
        text = fh.read().replace("e000", eid).replace("the_slug", args.slug)
    with open(os.path.join(folder, "episode.py"), "w") as fh:
        fh.write(text)
    shutil.copy(os.path.join(EPISODES, "_template", "review.json"), folder)
    say(f"created {folder}. Fill META first, then run: check {eid}")


# ---------------------------------------------------------------- building

def report(problems):
    for p in problems:
        say("PROBLEM:", p)
    say("lint clean" if not problems else f"{len(problems)} problem(s)")


def cmd_lint(args):
    ep = load_episode(args.episode)
    data, problems = ep.run("lint")
    problems += [f"REPEAT: {c}" for c in clashes(ep.meta, load_json(REGISTRY, []))]
    say(f"{len(data['shots'])} shots, {data['total']:.0f}s, {len(data['cues'])} sound cues")
    report(problems)
    return 1 if problems else 0


def shots_arg(args):
    return [s.strip() for s in args.shots.split(",")] if getattr(args, "shots", None) else None


def contact_sheet(folder, out, cols=5):
    files = sorted(glob.glob(os.path.join(folder, "*.png")))
    if not files or not shutil.which("ffmpeg"):
        return
    rows = (len(files) + cols - 1) // cols
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-pattern_type", "glob", "-i",
                    os.path.join(folder, "*.png"), "-vf", f"scale=480:-1,tile={cols}x{rows}:padding=6:color=white",
                    "-frames:v", "1", out], check=False)


def cmd_board(args):
    ep = load_episode(args.episode)
    data, problems = ep.run("board", only=shots_arg(args), log=say)
    sheet = os.path.join(ep.out, "board.png")
    contact_sheet(os.path.join(ep.out, "board"), sheet)
    report(problems)
    say(f"look at every still in {os.path.join(ep.out, 'board')} (overview: {sheet})")


def cmd_render(args):
    ep = load_episode(args.episode)
    data, problems = ep.run("render", quality=args.quality, only=shots_arg(args), log=say)
    report(problems)


def cmd_audio(args):
    from studio import audio
    ep = load_episode(args.episode)
    ep.run("lint")
    info = audio.render(os.path.join(ep.out, "timeline.json"), os.path.join(ep.out, "audio.wav"))
    say("audio:", info)


def cmd_assemble(args):
    from studio import style
    folder = find_episode(args.episode)
    out = os.path.join(folder, "out")
    tl = load_json(os.path.join(out, "timeline.json"), None)
    if tl is None or not shutil.which("ffmpeg"):
        sys.exit("need out/timeline.json (run lint) and ffmpeg on the PATH")
    only = shots_arg(args)
    parts, missing = [], []
    for sh in tl["shots"]:
        if only and sh["shot"] not in only and sh["shot"][3:] not in only:
            continue
        d = os.path.join(out, f"frames_{args.quality}", sh["shot"])
        have = len(glob.glob(os.path.join(d, "*.png")))
        if have < sh["frames"]:
            missing.append(f"{sh['shot']} ({have}/{sh['frames']})")
        parts.append((d, sh))
    if missing:
        sys.exit("frames missing, run render first: " + ", ".join(missing))
    lst = os.path.join(out, "concat.txt")
    with open(lst, "w") as fh:
        for d, sh in parts:
            for f in range(1, sh["frames"] + 1):
                fh.write(f"file '{os.path.join(d, f'{f:04d}.png')}'\nduration {1 / style.FPS:.6f}\n")
    name = f"{tl['meta']['id']}_{args.quality}" + ("_part" if only else "")
    video = os.path.join(out, name + ".mp4")
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst]
    wav = os.path.join(out, "audio.wav")
    if os.path.exists(wav):
        if only:
            cmd += ["-ss", str(parts[0][1]["start"])]
        cmd += ["-i", wav, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-vf", f"fps={style.DELIVERY_FPS},format=yuv420p", "-c:v", "libx264", "-crf", "16",
            "-preset", "slow", "-movflags", "+faststart", video]
    subprocess.run(cmd, check=True)
    say("wrote", video)
    flashes = flash_check(video)
    say("flash check:", "ok" if not flashes else f"FAIL - fast brightness changes near {flashes[:5]} s")
    return 1 if flashes else 0


def flash_check(video):
    """More than 3 big brightness jumps inside any second is not allowed
    (photosensitive viewers). Returns the times that break the rule."""
    r = subprocess.run(["ffmpeg", "-i", video, "-vf", "signalstats,metadata=print:key=lavfi.signalstats.YAVG",
                        "-an", "-f", "null", "-"], capture_output=True, text=True)
    ys = [float(l.split("=")[-1]) for l in r.stderr.splitlines() if "YAVG=" in l]
    from studio import style
    fps = style.DELIVERY_FPS
    jumps = [i for i in range(1, len(ys)) if abs(ys[i] - ys[i - 1]) > 25.5]
    bad = []
    for i in jumps:
        if sum(1 for j in jumps if i <= j < i + fps) > 3:
            bad.append(round(i / fps, 1))
    return bad


def cmd_thumb(args):
    from studio import brandkit
    ep = load_episode(args.episode)
    brandkit.thumbnail(ep, os.path.join(ep.out, "thumbnail.png"))
    say("wrote", os.path.join(ep.out, "thumbnail.png"))


def cmd_package(args):
    folder = find_episode(args.episode)
    out = os.path.join(folder, "out")
    tl = load_json(os.path.join(out, "timeline.json"), None)
    review = load_json(os.path.join(folder, "review.json"), {})
    need = []
    for k, v in review.get("checks", {}).items():
        if v is not True:
            need.append(k)
    if not review.get("reviewed_by") or not review.get("watched_full_video_date"):
        need.append("reviewed_by / watched_full_video_date")
    if need or not review.get("checks"):
        sys.exit("NOT PACKAGED. A person must watch the whole final video and sign review.json. Open items: "
                 + "; ".join(need or ["review.json is empty"]))
    eid = tl["meta"]["id"]
    video = os.path.join(out, f"{eid}_final.mp4")
    files = [video, os.path.join(out, "thumbnail.png"), os.path.join(folder, "metadata.json")]
    for f in files:
        if not os.path.exists(f):
            sys.exit(f"missing {f}")
    dest = os.path.join(out, "upload")
    os.makedirs(dest, exist_ok=True)
    for f in files:
        shutil.copy(f, dest)
    reg = load_json(REGISTRY, [])
    m = tl["meta"]
    entry = dict(id=m["id"], slug=m["slug"], title=m["title"], goal=m["goal"], goal_object=m["goal_object"],
                 concept=m["concept"], skill=m["skill"], time=m["time"], status="packaged")
    reg = [e for e in reg if e["id"] != m["id"]] + [entry]
    with open(REGISTRY, "w") as fh:
        json.dump(sorted(reg, key=lambda e: e["id"]), fh, indent=1)
    say(f"upload folder ready: {dest}. Registry updated. Follow brand/youtube/upload-checklist.md")


def cmd_sheet(args):
    from studio import brandkit
    brandkit.model_sheet(os.path.join(ROOT, "brand", "assets", "model-sheet"))
    contact_sheet(os.path.join(ROOT, "brand", "assets", "model-sheet"), os.path.join(ROOT, "brand", "assets", "model-sheet.png"), 4)


def cmd_props(args):
    from studio import brandkit
    brandkit.prop_sheet(os.path.join(ROOT, "brand", "assets", "prop-sheet"))
    contact_sheet(os.path.join(ROOT, "brand", "assets", "prop-sheet"), os.path.join(ROOT, "brand", "assets", "prop-sheet.png"), 6)


def cmd_brand(args):
    from studio import audio, brandkit
    brandkit.brand_assets(os.path.join(ROOT, "brand", "assets"), only=args.only)
    audio.logo_sting(os.path.join(ROOT, "brand", "assets", "audio-logo.wav"))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser(prog="piloo", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("ideas", "status", "sheet", "props"):
        sub.add_parser(name)
    b = sub.add_parser("brand")
    b.add_argument("--only", default=None)
    for name in ("check", "lint", "audio", "thumb", "package"):
        sub.add_parser(name).add_argument("episode")
    sub.add_parser("new").add_argument("slug")
    for name in ("board", "render", "assemble"):
        sp = sub.add_parser(name)
        sp.add_argument("episode")
        sp.add_argument("--shots", default=None)
        if name != "board":
            sp.add_argument("--quality", default="preview", choices=("board", "preview", "final"))
    args = ap.parse_args(argv)
    code = globals()[f"cmd_{args.cmd}"](args)
    sys.exit(code or 0)


if __name__ == "__main__":
    main()
