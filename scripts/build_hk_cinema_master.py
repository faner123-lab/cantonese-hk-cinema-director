#!/usr/bin/env python3
"""
Cantonese HK Cinema Master Cut & Bilingual Subtitle Builder (720p60 / -14 LUFS).

Key engineering features:
  - Decoupled Video/Audio transitions: custom per-seam `xfade` for visuals,
    independent `afade + adelay + amix=normalize=0` for audio (zero clipped syllables,
    preserves delicate 0.10s door knocks or sighs during long visual dissolves!).
  - Supports optional 100% original-speed mid-film HK Cinema Intertitle Card insert
    (no cheap slow-motion hacks!).
  - Pixel-matched HK Cinema Bilingual ASS Subtitles (KaiTi 48 + Georgia 34, single-line crisp outline).

Usage:
  python build_hk_cinema_master.py --config project_cut.json

Example JSON schema:
{
  "output": "final_720p60_master.mp4",
  "work_dir": "_tmp_master",
  "width": 1280,
  "height": 720,
  "fps": 60,
  "end_fade_black": 0.40,
  "segments": [
    {
      "name": "S01",
      "video": "clips/S01.mp4",
      "audio": null,
      "dur": 16.96,
      "v_pad": 0.0,
      "a_pad": 0.0,
      "xf_d": 0.16,
      "xf_t": "fadewhite",
      "af_in": 0.02,
      "af_out": 0.16,
      "intertitle": null
    },
    {
      "name": "S05",
      "video": "clips/S05.mp4",
      "audio": null,
      "dur": 17.08,
      "v_pad": 0.0,
      "a_pad": 0.05,
      "xf_d": 0.16,
      "xf_t": "fade",
      "af_in": 0.10,
      "af_out": 0.15,
      "intertitle": {
        "video": "_tmp_master/s05_intertitle.mp4",
        "live_dur": 16.06,
        "card_dur": 1.14,
        "xf_in": 0.12
      }
    }
  ],
  "subtitles": [
    {"seg": "S01", "start": 0.08, "end": 2.02, "zh": "整本书背烂了 还是五十九分", "en": "Memorized the whole book and still got 59"}
  ]
}
"""
import argparse
import json
import pathlib
import subprocess
import sys


def fmt_ts(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def write_hk_ass(subtitles: list[dict], offsets: dict[str, float], ass_path: pathlib.Path, w: int, h: int) -> None:
    zh_size = int(round(48 * (h / 720.0)))
    en_size = int(round(34 * (h / 720.0)))
    zh_mv = int(round(76 * (h / 720.0)))
    en_mv = int(round(30 * (h / 720.0)))

    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: ZH,KaiTi,{zh_size},&H00FFFFFF,&H000000FF,&H00000000,&HC0000000,-1,0,0,0,100,100,1.2,0,1,1.85,2.5,2,36,36,{zh_mv},1
Style: EN,Georgia,{en_size},&H00FFFFFF,&H000000FF,&H00000000,&HC0000000,-1,0,0,0,94,100,0.3,0,1,1.60,2.3,2,36,36,{en_mv},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    for item in subtitles:
        base = offsets[item["seg"]]
        st = fmt_ts(base + float(item["start"]))
        ed = fmt_ts(base + float(item["end"]))
        lines.append(f"Dialogue: 1,{st},{ed},ZH,,0,0,0,,{item['zh']}")
        if item.get("en"):
            lines.append(f"Dialogue: 0,{st},{ed},EN,,0,0,0,,{item['en']}")
    ass_path.parent.mkdir(parents=True, exist_ok=True)
    ass_path.write_text("\n".join(lines), encoding="utf-8-sig")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build 720p60 Cantonese HK Cinema Master Cut from JSON spec.")
    parser.add_argument("--config", type=pathlib.Path, required=True, help="Path to JSON cut configuration")
    args = parser.parse_args()

    cfg_dir = args.config.parent.resolve()
    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    w = int(cfg.get("width", 1280))
    h = int(cfg.get("height", 720))
    fps = int(cfg.get("fps", 60))
    end_fade = float(cfg.get("end_fade_black", 0.40))

    def resolve_path(p: str) -> pathlib.Path:
        pp = pathlib.Path(p)
        return pp if pp.is_absolute() else (cfg_dir / pp).resolve()

    out_mp4 = resolve_path(cfg["output"])
    work_dir = resolve_path(cfg.get("work_dir", "_tmp_master"))
    work_dir.mkdir(parents=True, exist_ok=True)
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    ass_path = work_dir / "hk_cinema_bilingual.ass"

    segments = cfg["segments"]
    offsets: dict[str, float] = {}
    cur = 0.0
    for s in segments:
        offsets[s["name"]] = cur
        cur += float(s["dur"]) - float(s.get("xf_d", 0.0))
    print("Timeline Offsets (s):", {k: round(v, 3) for k, v in offsets.items()}, f"| Total ≈ {cur:.3f}s")

    write_hk_ass(cfg.get("subtitles", []), offsets, ass_path, w, h)

    inputs: list[str] = []
    vid_idx: dict[str, int] = {}
    aud_idx: dict[str, int] = {}
    card_idx: dict[str, int] = {}
    idx = 0

    for s in segments:
        name = s["name"]
        inputs += ["-i", str(resolve_path(s["video"]))]
        vid_idx[name] = idx
        idx += 1
        if s.get("audio"):
            inputs += ["-i", str(resolve_path(s["audio"]))]
            aud_idx[name] = idx
            idx += 1
        else:
            aud_idx[name] = vid_idx[name]
        if s.get("intertitle"):
            inputs += ["-i", str(resolve_path(s["intertitle"]["video"]))]
            card_idx[name] = idx
            idx += 1

    fc_parts: list[str] = []
    for i, s in enumerate(segments):
        name = s["name"]
        vi = vid_idx[name]
        ai = aud_idx[name]
        dur = float(s["dur"])
        v_pad = float(s.get("v_pad", 0.0))
        a_pad = float(s.get("a_pad", 0.0))
        af_in = float(s.get("af_in", 0.04))
        af_out = float(s.get("af_out", 0.12))
        off_ms = int(round(offsets[name] * 1000))

        if s.get("intertitle"):
            it = s["intertitle"]
            live_dur = float(it["live_dur"])
            card_dur = float(it["card_dur"])
            xf_in = float(it["xf_in"])
            ci = card_idx[name]
            fc_parts.append(
                f"[{vi}:v]scale={w}:{h}:flags=lanczos,unsharp=3:3:0.35:3:3:0.0,fps={fps},format=yuv420p,"
                f"trim=start=0:duration={live_dur:.6f},settb=AVTB,setpts=PTS-STARTPTS[v{i}_live]"
            )
            fc_parts.append(
                f"[{ci}:v]scale={w}:{h}:flags=lanczos,fps={fps},format=yuv420p,"
                f"trim=start=0:duration={card_dur:.6f},settb=AVTB,setpts=PTS-STARTPTS[v{i}_card]"
            )
            fc_parts.append(
                f"[v{i}_live][v{i}_card]xfade=transition=fade:duration={xf_in:.6f}:offset={live_dur - xf_in:.6f},"
                f"trim=start=0:duration={dur:.6f},settb=AVTB,setpts=PTS-STARTPTS[v{i}]"
            )
        else:
            v_pad_f = f",tpad=stop_mode=clone:stop_duration={v_pad:.6f}" if v_pad > 0 else ""
            fc_parts.append(
                f"[{vi}:v]scale={w}:{h}:flags=lanczos,unsharp=3:3:0.35:3:3:0.0,fps={fps},format=yuv420p{v_pad_f},"
                f"trim=start=0:duration={dur:.6f},settb=AVTB,setpts=PTS-STARTPTS[v{i}]"
            )

        a_pad_f = f",apad=pad_dur={a_pad:.6f}" if a_pad > 0 else ""
        fades = []
        if af_in > 0:
            fades.append(f"afade=t=in:st=0:d={af_in:.4f}:curve=qsin")
        if af_out > 0:
            fades.append(f"afade=t=out:st={max(0.0, dur - af_out):.4f}:d={af_out:.4f}:curve=qsin")
        fade_chain = ("," + ",".join(fades)) if fades else ""
        delay_chain = f",adelay={off_ms}|{off_ms}" if off_ms > 0 else ""
        fc_parts.append(
            f"[{ai}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo{a_pad_f},"
            f"atrim=start=0:duration={dur:.6f},asetpts=PTS-STARTPTS{fade_chain}{delay_chain}[a{i}]"
        )

    prev_v = "v0"
    cur_len = float(segments[0]["dur"])
    for i in range(len(segments) - 1):
        xf_d = float(segments[i].get("xf_d", 0.16))
        xf_t = segments[i].get("xf_t") or "fade"
        nxt_dur = float(segments[i + 1]["dur"])
        offset = cur_len - xf_d
        out_v = f"vx{i+1}"
        fc_parts.append(f"[{prev_v}][v{i+1}]xfade=transition={xf_t}:duration={xf_d:.6f}:offset={offset:.6f}[{out_v}]")
        prev_v = out_v
        cur_len = offset + nxt_dur

    ass_esc = str(ass_path).replace("\\", "/").replace(":", "\\:")
    fade_out_f = f"fade=t=out:st={max(0.0, cur_len - end_fade):.3f}:d={end_fade:.3f}," if end_fade > 0 else ""
    fc_parts.append(f"[{prev_v}]{fade_out_f}ass='{ass_esc}'[vout]")

    a_inputs = "".join(f"[a{i}]" for i in range(len(segments)))
    fc_parts.append(
        f"{a_inputs}amix=inputs={len(segments)}:duration=longest:normalize=0:dropout_transition=0,"
        f"atrim=start=0:duration={cur_len:.6f},asetpts=PTS-STARTPTS,"
        f"loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
    )

    cmd = [
        "ffmpeg", "-y",
        *inputs,
        "-filter_complex", ";".join(fc_parts),
        "-map", "[vout]",
        "-map", "[aout]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart",
        str(out_mp4),
    ]
    print(f"Rendering {w}x{h}@{fps}fps Master Cut ({cur_len:.3f}s) -> {out_mp4} ...", flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(r.stderr[-3000:], file=sys.stderr)
        return r.returncode
    print(f"SUCCESS -> {out_mp4} ({out_mp4.stat().st_size / 1024 / 1024:.2f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
