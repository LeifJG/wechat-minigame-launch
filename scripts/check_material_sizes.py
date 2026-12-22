"""Validate WeChat mini-game upload materials: real format, dimensions, duration, codec and byte caps.

Generic, brand-neutral companion script for the wechat-minigame-launch skill.

Usage:
    python check_material_sizes.py [PROJECT_ROOT]
    set FFPROBE=/path/to/ffprobe   (or put ffprobe on PATH; ffmpeg is needed for video checks)

PROJECT_ROOT defaults to the current working directory. The script assumes the recommended layout
(see references/material-specs.md). If a new project uses different folder/file names, edit the
constants and folder scans below. Exit code 0 = every checked file passes. Byte limits are deliberately
strict: 200KB -> <=199,500 bytes, 80KB -> <=80,000, 500KB -> <=499,000. Actual file bytes are used,
never the rounded KB shown by a file manager.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
MAX_200K = 199_500       # stricter than both 200,000 and 200 KiB (204,800)
MAX_80K = 80_000         # stricter than both 80,000 and 80 KiB (81,920)
MAX_COVER_500K = 499_000 # stricter than both 500,000 and 500 KiB (512,000)
MAX_50MIB = 50 * 1024 * 1024
MAX_100MIB = 100 * 1024 * 1024
GAME_CIRCLE_COUNT = 12   # set 0 to skip the game-circle pack, or change for your posting cadence
PROMO_VERTICAL_VIDEO = "docs/promo/video/promo-vertical-9x16.mp4"   # optional
PROMO_VERTICAL_COVER = "docs/promo/video/promo-vertical-cover.jpg"  # required only if the video exists

rows: list[tuple[str, str, str, int, str, str]] = []
failures: list[str] = []


def fail(msg: str) -> None:
    failures.append(msg)


def check_image(rel: str, formats: tuple[str, ...], size: tuple[int, int] | None,
                max_bytes: int | None, note: str) -> None:
    p = ROOT / rel
    if not p.exists():
        fail(f"MISSING {rel}")
        rows.append((rel, "-", "-", 0, note, "MISSING"))
        return
    try:
        im = Image.open(p)
        real_fmt, real_size = im.format, im.size
    except Exception as exc:  # noqa: BLE001
        fail(f"UNREADABLE {rel}: {exc}")
        rows.append((rel, "?", "?", p.stat().st_size, note, "UNREADABLE"))
        return
    b = p.stat().st_size
    problems: list[str] = []
    if real_fmt not in formats:
        problems.append(f"format {real_fmt} not in {formats}")
    if size is not None and real_size != size:
        problems.append(f"size {real_size[0]}x{real_size[1]} != {size[0]}x{size[1]}")
    if max_bytes is not None and b > max_bytes:
        problems.append(f"{b} bytes > {max_bytes}")
    status = "OK" if not problems else "FAIL: " + "; ".join(problems)
    if problems:
        fail(f"{rel}: {status}")
    rows.append((rel, str(real_fmt), f"{real_size[0]}x{real_size[1]}", b, note, status))


def folder(rel: str, pattern: str, expected: int, formats: tuple[str, ...],
           size: tuple[int, int] | None, max_bytes: int | None, note: str) -> None:
    d = ROOT / rel
    if not d.is_dir():
        fail(f"MISSING DIR {rel}")
        rows.append((rel + "/", "-", "-", 0, note, "MISSING DIR"))
        return
    files = sorted(p for p in d.glob(pattern) if p.is_file())
    if len(files) != expected:
        fail(f"{rel}: {pattern} count {len(files)} != {expected}")
    if not files:
        rows.append((rel + "/" + pattern, "-", "-", 0, note, "NO FILES"))
    for p in files:
        check_image(p.relative_to(ROOT).as_posix(), formats, size, max_bytes, note)


def find_ffprobe() -> str | None:
    env = os.environ.get("FFPROBE")
    if env and Path(env).exists():
        return env
    return shutil.which("ffprobe")


def check_video(rel: str, width: int, height: int, dmin: float, dmax: float,
                max_bytes: int, note: str) -> None:
    p = ROOT / rel
    if not p.exists():
        fail(f"MISSING {rel}")
        rows.append((rel, "MP4?", "-", 0, note, "MISSING"))
        return
    b = p.stat().st_size
    status = "OK" if b <= max_bytes else f"FAIL: {b} bytes > {max_bytes}"
    fmt, size_s = "MP4", f"{width}x{height}"
    ffprobe = find_ffprobe()
    if not ffprobe:
        status = "FAIL: ffprobe not found (put it on PATH or set FFPROBE)"
    else:
        try:
            info = json.loads(subprocess.check_output([
                ffprobe, "-v", "error", "-show_entries",
                "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate",
                "-of", "json", str(p),
            ], text=True))
            streams = info.get("streams", [])
            v = next((s for s in streams if s.get("codec_type") == "video"), None)
            a = next((s for s in streams if s.get("codec_type") == "audio"), None)
            dur = float(info["format"]["duration"])
            fmt = f"{v.get('codec_name', '?') if v else '?'}+{a.get('codec_name', '?') if a else 'no-audio'}"
            size_s = f"{v.get('width')}x{v.get('height')} {dur:.2f}s {v.get('r_frame_rate')}" if v else f"? {dur:.2f}s"
            problems: list[str] = []
            if b > max_bytes:
                problems.append(f"{b} bytes > {max_bytes}")
            if not v or v.get("codec_name") != "h264":
                problems.append("video codec must be h264")
            if not a or a.get("codec_name") != "aac":
                problems.append("audio codec must be aac")
            if v and (v.get("width"), v.get("height")) != (width, height):
                problems.append(f"video {v.get('width')}x{v.get('height')} != {width}x{height}")
            if not (dmin <= dur <= dmax):
                problems.append(f"duration {dur:.2f}s outside {dmin:g}-{dmax:g}s")
            status = "OK" if not problems else "FAIL: " + "; ".join(problems)
        except Exception as exc:  # noqa: BLE001
            status = f"FAIL: ffprobe {exc}"
    if status != "OK":
        fail(f"{rel}: {status}")
    rows.append((rel, fmt, size_s, b, note, status))


# ---- 1. Universal promo cover: JPEG 650x250, <=80KB; keep a copy at docs/promo/ for easy upload ----
for rel in ("docs/promo/cover-650x250.jpg", "docs/promo/mp/cover-650x250.jpg"):
    check_image(rel, ("JPEG",), (650, 250), MAX_80K, "通用素材封面")

# ---- 2. Detailed promo images: JPEG/PNG, <=200KB each; every uploadable dir (delivery + hi-res) ----
folder("docs/promo/mp-horizontal-1280x720", "*", 3, ("JPEG", "PNG"), (1280, 720), MAX_200K, "详细推广图·横版交付 1280×720")
folder("docs/promo/mp-vertical-720x1280", "*", 3, ("JPEG", "PNG"), (720, 1280), MAX_200K, "详细推广图·竖版交付 720×1280")
folder("docs/promo/mp", "horizontal-*", 3, ("JPEG", "PNG"), (1920, 1080), MAX_200K, "详细推广图·横版高清 1920×1080")
folder("docs/promo/mp", "vertical-*", 3, ("JPEG", "PNG"), (1080, 1920), MAX_200K, "详细推广图·竖版高清 1080×1920")

# ---- 3. QR posters (horizontal + vertical) and read-only mini-program QR source ----
folder("docs/promo/qr", "horizontal-*", 3, ("JPEG", "PNG"), (1280, 720), MAX_200K, "扫码海报·横版")
folder("docs/promo/qr", "vertical-*", 3, ("JPEG", "PNG"), (720, 1280), MAX_200K, "扫码海报·竖版")
qr_dir = ROOT / "docs/promo/qr"
qr_files = sorted(qr_dir.glob("*qr*.png")) if qr_dir.is_dir() else []
if not qr_files:
    fail("MISSING docs/promo/qr/*qr*.png (mini-program QR source; keep read-only and scan-test it)")
for p in qr_files:
    check_image(p.relative_to(ROOT).as_posix(), ("PNG",), None, None, "小程序码原图（只读，不压不改）")

# ---- 4. Game circle images: JPEG 1080x1080, <=200KB each ----
if GAME_CIRCLE_COUNT > 0:
    folder("docs/game-circle/images", "*", GAME_CIRCLE_COUNT, ("JPEG",), (1080, 1080), MAX_200K, "游戏圈配图")

# ---- 5. Share images / icons (PNG) ----
check_image("docs/share/share_card.png", ("PNG",), (500, 400), None, "分享图 5:4")
if (ROOT / "docs/share/share_card_2x.png").exists():
    check_image("docs/share/share_card_2x.png", ("PNG",), (1000, 800), None, "分享图高清 2x")

icon_dir = ROOT / "docs/icon"
final_icons = sorted(p for p in icon_dir.glob("icon_final*.png") if "preview" not in p.stem.lower()) if icon_dir.is_dir() else []
if not final_icons:
    fail("MISSING docs/icon/icon_final*.png (expected icon_final.png 512×512 and icon_final_144.png 144×144)")
for p in final_icons:
    expected = (144, 144) if ("144" in p.stem) else (512, 512)
    check_image(p.relative_to(ROOT).as_posix(), ("PNG",), expected, None, "图标")
if not any("144" not in p.stem for p in final_icons):
    fail("MISSING 512×512 main icon in docs/icon/icon_final*.png")
if not any("144" in p.stem for p in final_icons):
    fail("MISSING 144×144 small icon in docs/icon/icon_final*.png")
for p in sorted(icon_dir.glob("icon_*.png")) if icon_dir.is_dir() else []:
    if p in final_icons or "preview" in p.stem.lower():
        continue
    expected = (144, 144) if ("144" in p.stem) else (512, 512)
    check_image(p.relative_to(ROOT).as_posix(), ("PNG",), expected, None, "图标备选/圆形")

# ---- 6. Real gameplay videos + covers ----
# 16:9 real gameplay: 2 clips, 1920x1080, 20-30s, H.264+AAC, <50MB each; cover JPG-only, 1920x1080, <=500KB.
event_dir = ROOT / "docs/promo/video/events"
if not event_dir.is_dir():
    fail("MISSING DIR docs/promo/video/events")
else:
    mp4s = sorted(event_dir.glob("*.mp4"))
    if len(mp4s) != 2:
        fail(f"docs/promo/video/events: *.mp4 count {len(mp4s)} != 2")
    for p in mp4s:
        check_video(p.relative_to(ROOT).as_posix(), 1920, 1080, 20.0, 30.0, MAX_50MIB, "实机横版视频（真实对局录屏）")
    covers = sorted(p for p in event_dir.glob("cover-*") if p.is_file())
    if len(covers) != 2:
        fail(f"docs/promo/video/events: cover-* count {len(covers)} != 2 (covers must be JPG)")
    for p in covers:
        check_image(p.relative_to(ROOT).as_posix(), ("JPEG",), (1920, 1080), MAX_COVER_500K, "实机横版视频封面（仅 JPG，含 Logo/游戏名/主视觉）")

# 9:16 real gameplay: 1 clip delivered as 1080x1920 + 720x1280, 20-30s, H.264+AAC, <50MB each.
vert_dir = ROOT / "docs/promo/video/vertical"
if not vert_dir.is_dir():
    fail("MISSING DIR docs/promo/video/vertical")
else:
    v_mp4s = sorted(vert_dir.glob("*.mp4"))
    if len(v_mp4s) != 2:
        fail(f"docs/promo/video/vertical: *.mp4 count {len(v_mp4s)} != 2 (1080x1920 + 720x1280 delivery)")
    for p in v_mp4s:
        stem = p.stem
        if "1080x1920" in stem:
            w, h = 1080, 1920
        elif "720x1280" in stem:
            w, h = 720, 1280
        else:
            fail(f"{p.relative_to(ROOT).as_posix()}: filename must include 1080x1920 or 720x1280 to infer expected size")
            w, h = 0, 0
        check_video(p.relative_to(ROOT).as_posix(), w, h, 20.0, 30.0, MAX_50MIB, "实机竖版视频（真实对局录屏）")
    v_covers = sorted(p for p in vert_dir.glob("cover-*") if p.is_file())
    if len(v_covers) != 2:
        fail(f"docs/promo/video/vertical: cover-* count {len(v_covers)} != 2 (1080p cover + 720p cover, JPG only)")
    for p in v_covers:
        if "1080x1920" in p.stem:
            w, h, cap = 1080, 1920, MAX_COVER_500K
        elif "720x1280" in p.stem:
            w, h, cap = 720, 1280, MAX_200K
        else:
            fail(f"{p.relative_to(ROOT).as_posix()}: cover filename must include 1080x1920 or 720x1280")
            w, h, cap = 0, 0, None
        check_image(p.relative_to(ROOT).as_posix(), ("JPEG",), (w, h), cap, "实机竖版视频封面（仅 JPG，含 Logo/游戏名/主视觉）")

# Optional vertical promo clip (not real-gameplay long recording): 720x1280, 10-20s, <100MB, cover JPG <=200KB.
if (ROOT / PROMO_VERTICAL_VIDEO).exists():
    check_video(PROMO_VERTICAL_VIDEO, 720, 1280, 10.0, 20.0, MAX_100MIB, "竖版宣传片（可选，非实机长录屏）")
    check_image(PROMO_VERTICAL_COVER, ("JPEG",), (720, 1280), MAX_200K, "竖版宣传片封面（仅 JPG）")

# ---- report ----
w_file = max(len(r[0]) for r in rows) if rows else 10
print(f"{'file':<{w_file}}  {'format':<14} {'size':<24} {'bytes':>9} {'KiB':>7}  status")
print("-" * (w_file + 82))
for rel, fmt, size_s, b, _note, status in rows:
    print(f"{rel:<{w_file}}  {fmt:<14} {size_s:<24} {b:>9} {b / 1024:>7.1f}  {status}")
print()
if failures:
    print(f"FAILED: {len(failures)} issue(s)")
    for f in failures:
        print("  -", f)
    sys.exit(1)
print(f"ALL MATERIAL SIZE CHECKS PASSED ({len(rows)} files)")
