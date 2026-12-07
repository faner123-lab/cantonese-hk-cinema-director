#!/usr/bin/env python3
"""
0.1s Cantonese HK Cinema Video Prompt Mechanical Linter
Checks:
  1. Accidental quotes ("..." or “...”) in prompt body outside {dialogue} (prevents unwanted white screen text)
  2. Pink-elephant negative phrasing (不要/禁止出现乱码/变形/穿帮 etc.)
  3. Reference asset limit (--ref <= 7 or @图片/@音频 unique tags <= 7)
  4. Spoken dialogue character count & speaking rate against target duration (ideal 4.3 - 5.6 chars/s)
  5. Premature tail-blur warning (full-screen motion blur held too early before final words finish)
"""
import argparse
import pathlib
import re
import sys


PINK_ELEPHANT_PATTERNS = [
    r"不要出现.{0,8}(乱码|字幕|文字|水印|畸形|变形|穿帮|多手|多指|分身|双胞胎)",
    r"禁止出现.{0,8}(乱码|字幕|文字|水印|畸形|变形|穿帮|分身|双胞胎)",
    r"严禁.{0,6}(人脸变形|嘴型崩|串脸|乱码|水印)",
]

PREMATURE_BLUR_PATTERNS = [
    r"(提前|最后\s*1[\.0-9]*\s*秒).{0,12}(满屏模糊|纯色模糊|横甩模糊|白雾遮满)",
    r"(满屏横向模糊|满屏模糊).{0,10}(持续|保持).{0,6}(末帧|结尾)",
]


def count_spoken_chars(text: str) -> int:
    # Count CJK chars + English word tokens inside {dialogue}
    cjk = re.findall(r"[\u4e00-\u9fff]", text)
    eng = re.findall(r"[A-Za-z]+", text)
    return len(cjk) + len(eng)


def lint_prompt(content: str, duration: float | None, allow_quotes: bool = False) -> tuple[list[str], list[str], dict]:
    errors: list[str] = []
    warnings: list[str] = []

    # Extract dialogue blocks {...}
    dialogues = re.findall(r"\{([^{}]+)\}", content)
    spoken_total = sum(count_spoken_chars(d) for d in dialogues)
    body_no_dialogue = re.sub(r"\{[^{}]+\}", " ", content)

    # 1. Check accidental quotes outside dialogue (ignoring markdown code blocks)
    if not allow_quotes:
        cleaned = re.sub(r"```[\s\S]*?```", "", body_no_dialogue)
        bad_quotes = re.findall(r'[“”"]', cleaned)
        if bad_quotes:
            errors.append(
                f"Detected {len(bad_quotes)} quote mark(s) outside {{dialogue}} blocks. "
                "Video models often render quoted terms as ugly on-screen white text; remove quotes or move spoken lines into {{...}}."
            )

    # 2. Check pink-elephant negative prompts
    for pat in PINK_ELEPHANT_PATTERNS:
        m = re.search(pat, content)
        if m:
            warnings.append(
                f"Pink-elephant negative phrasing detected ('{m.group(0)}'). "
                "Prefer positive visual constraints (e.g. '桌面纯净无印刷文字', '背景路人保持柔和侧后背影')."
            )

    # 3. Check reference count
    refs = set(re.findall(r"@(?:图片|视频|音频)\d+", content))
    if len(refs) > 7:
        errors.append(f"Reference asset count is {len(refs)} ({sorted(refs)}), exceeding the safe limit of <= 7.")

    # 4. Check speaking rate
    rate = None
    if duration and duration > 0 and spoken_total > 0:
        rate = spoken_total / duration
        if rate > 5.8:
            errors.append(
                f"Dialogue too dense: {spoken_total} spoken units in {duration:.1f}s ({rate:.2f}/s > 5.8/s). "
                "Trim copy to prevent rushed delivery or clipped endings."
            )
        elif rate > 5.4:
            warnings.append(
                f"Slightly fast speaking rate: {spoken_total} units in {duration:.1f}s ({rate:.2f}/s; sweet spot 4.3-5.4/s)."
            )
        elif rate < 3.4:
            warnings.append(
                f"Sparse dialogue: {spoken_total} units in {duration:.1f}s ({rate:.2f}/s); ensure visual action fills silent beats."
            )

    # 5. Check premature tail-blur risk
    for pat in PREMATURE_BLUR_PATTERNS:
        m = re.search(pat, content)
        if m:
            warnings.append(
                f"Premature tail-blur risk ('{m.group(0)}'). Keep picture sharp until the final syllable finishes, "
                "or hold steady to final frame for clean post-production transitions."
            )

    stats = {
        "dialogue_blocks": len(dialogues),
        "spoken_units": spoken_total,
        "speaking_rate": round(rate, 2) if rate is not None else None,
        "unique_refs": sorted(refs),
    }
    return errors, warnings, stats


def main() -> int:
    parser = argparse.ArgumentParser(description="Lint Cantonese HK Cinema video prompts before generation.")
    parser.add_argument("prompt_file", type=pathlib.Path, help="Path to prompt markdown/text file")
    parser.add_argument("--duration", type=float, default=None, help="Target clip duration in seconds (e.g. 16 or 17)")
    parser.add_argument("--allow-quotes", action="store_true", help="Skip non-dialogue quote mark error check")
    args = parser.parse_args()

    if not args.prompt_file.exists():
        print(f"ERROR: File not found: {args.prompt_file}", file=sys.stderr)
        return 2

    text = args.prompt_file.read_text(encoding="utf-8")
    errors, warnings, stats = lint_prompt(text, args.duration, args.allow_quotes)

    print(f"Prompt Lint Summary -> {args.prompt_file.name}")
    print(f"  Dialogue blocks : {stats['dialogue_blocks']}")
    print(f"  Spoken units    : {stats['spoken_units']}" + (f" ({stats['speaking_rate']} units/s)" if stats['speaking_rate'] else ""))
    print(f"  Unique @refs    : {len(stats['unique_refs'])} {stats['unique_refs']}")

    for w in warnings:
        print(f"  [WARN]  {w}")
    for e in errors:
        print(f"  [ERROR] {e}")

    if errors:
        print("RESULT: FAIL")
        return 1
    print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
