#!/usr/bin/env python3
"""
Pipeline completo de 1 comando para replicar o formato YouTube Shorts 3D (9:16) do Tatu
com alternância cinematográfica entre o Tatu 3D e animações 3D temáticas em tela cheia
(estilo Pixar/Illumination, mantendo voz Puck, trilha Lyria 4 e legendas Shorts):
1) Gera dublagem animada em PT-BR (gemini-3.8-flash-tts, voz Puck) + trilha (lyria-4)
2) Extrai timestamps palavra por palavra (gemini-transcribe-1)
3) Para cenas 'tatu': usa o vídeo-referência 3D silencioso + renders 3D oficiais com fala contínua
   Para cenas 'broll': gera animação 3D temática em tela cheia (sem o Tatu) para voice-over
4) Gera todas as cenas 3D em paralelo (gemini-omni-1.2-flash)
5) Alinha abertura de boca nas cenas 'tatu' (silencedetect + setpts), ajusta ritmo das cenas 'broll',
   queima legendas Shorts (.ass), mixa trilha (-18 dB) e gera folha de contato 3x2 de validação.
"""

import argparse
import base64
import json
import math
import re
import subprocess
import sys
import wave
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_LOCAL_RESOURCES = SKILL_DIR / "resources"
DEFAULT_THUMB_3D_ASSETS = SKILL_DIR.parent / "tatu-thumbnail-shorts" / "resources"
DEFAULT_MOTION_REF = DEFAULT_LOCAL_RESOURCES / "tatu_3d_motion_ref_3s_silent.mp4"
DEFAULT_OMNI_SCRIPT = (
    Path.home()
    / ".gemini"
    / "config"
    / "plugins"
    / "gemini-api"
    / "skills"
    / "gemini-omni-flash-api"
    / "scripts"
    / "video"
    / "generate_video.py"
)

VALID_3D_POSES = {
    "chocado": "chocado.png",
    "curioso": "curioso.png",
    "explicando": "explicando.png",
    "cetico": "cetico.png",
    "desconfiado": "desconfiado.png",
    "neutro": "neutro.png",
    "lado": "lado.png",
    "semi-costas": "semi-costas.png",
    "costas": "costas.png",
}

BROLL_TYPE_ALIASES = {"broll", "b-roll", "animacao", "animação", "tema", "cutaway", "visual"}

CHARACTER_ANCHOR_3D = (
    "Pixar and Illumination-style 3D CGI animated explainer video at 24fps with tactile materials, "
    "soft subsurface skin scattering, warm natural sunlight with subtle rim lighting, and cinematic "
    "shallow depth of field — strictly high-end stylized 3D CGI animation, never 2D flat cartoon. "
    "Vertical 9:16 framing, fixed static camera, single unbroken shot, no scene cuts. "
    "Character: the anthropomorphic golden-ochre 3D armadillo narrator standing full-body on a lush "
    "green grassy hilltop dotted with small white daisies (warm golden-ochre skin with subtle textured "
    "forearms, rosy snout, large pointed ears with peach inner ears, articulated banded brown-and-ochre "
    "armored shell and striped tail, thin round black-rimmed glasses, red knotted neckerchief around "
    "the neck, beige short-sleeve shirt, distressed dark brown canvas overalls with stitched chest "
    "pocket, brass buttons, and stitched square fabric patches on both knees, expressive clawed hands "
    "and feet)."
)

BROLL_STYLE_ANCHOR_3D = (
    "Pixar and Illumination-style 3D CGI educational cutaway animation at 24fps, matching a high-end "
    "stylized animated feature film aesthetic with tactile volumetric shaders, glowing translucent "
    "materials, luminous particles, rich volumetric lighting, and cinematic shallow depth of field — "
    "strictly stylized 3D CGI animation, never 2D flat cartoon, never photorealistic stock footage. "
    "Vertical 9:16 full-screen composition, smooth cinematic camera motion, clean visual storytelling "
    "with no on-screen text, no subtitles, and no armadillo character in the frame — pure thematic "
    "3D visual explanation."
)


def normalize_scene_type(scene: dict) -> str:
    raw = str(scene.get("type", "tatu")).strip().lower()
    if raw in ("tatu", "character", "narrator", "host"):
        return "tatu"
    if raw in BROLL_TYPE_ALIASES:
        return "broll"
    raise ValueError(
        f"Tipo de cena inválido '{raw}' na cena '{scene.get('id', '?')}'. "
        "Use 'tatu' ou 'broll' (aliases aceitos: animacao, tema, cutaway)."
    )


def run(cmd: list[str]):
    print(">", " ".join(cmd))
    subprocess.run(cmd, check=True)


def get_wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as wf:
        return round(wf.getnframes() / float(wf.getframerate()), 3)


def ffprobe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def has_audio_stream(path: Path) -> bool:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "a",
            "-show_entries",
            "stream=codec_type",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return bool(out)


def resolve_3d_pose_path(pose_name: str, assets_dir: Path) -> Path:
    filename = VALID_3D_POSES.get(pose_name)
    if not filename:
        valid = ", ".join(sorted(VALID_3D_POSES))
        raise ValueError(f"Pose 3D inválida '{pose_name}'. Opções válidas: {valid}")

    candidates = [
        assets_dir / filename,
        DEFAULT_LOCAL_RESOURCES / filename,
        DEFAULT_THUMB_3D_ASSETS / filename,
    ]
    for cand in candidates:
        if cand.exists():
            return cand
    searched = "\n  - ".join(str(c) for c in candidates)
    raise FileNotFoundError(f"Asset 3D '{filename}' não encontrado. Caminhos verificados:\n  - {searched}")


def prepare_silent_motion_ref(motion_ref: Path, work_dir: Path) -> Path:
    if not motion_ref.exists():
        raise FileNotFoundError(f"Vídeo-referência 3D não encontrado: {motion_ref}")
    if not has_audio_stream(motion_ref):
        return motion_ref
    dst = work_dir / f"{motion_ref.stem}_silent.mp4"
    if not dst.exists():
        run(["ffmpeg", "-y", "-i", str(motion_ref), "-c:v", "copy", "-an", str(dst)])
    return dst


def build_scene_prompt(
    scene: dict,
    clip_sec: int,
    has_extra_ref: bool,
    scene_type: str = "tatu",
    has_custom_refs: bool = False,
) -> str:
    if scene_type == "broll":
        ref_clause = (
            "Use the provided reference image(s) as visual inspiration for the 3D thematic elements "
            "and color palette. "
            if has_custom_refs
            else ""
        )
        return (
            f"{ref_clause}"
            f"{BROLL_STYLE_ANCHOR_3D} {scene['visual_prompt']} "
            f"Continuous, fluid {clip_sec}-second 3D visual demonstration designed to accompany an "
            "off-screen voice-over narrator, keeping the lower 25% of the frame visually uncluttered "
            "for subtitles. Subtle atmospheric ambient sound only, no speaking characters on screen."
        )

    if has_extra_ref:
        ref_clause = (
            "Use the first reference image for the 3D armadillo character's pose and expressive face, "
            "the second reference image to lock his exact 3D proportions, round black glasses, red "
            "neckerchief, and patched brown overalls, and the reference video for the exact Pixar-like "
            "3D CGI rendering quality, 24fps fluid character animation, natural warm sunlight, and "
            "lush green daisy hilltop environment."
        )
    else:
        ref_clause = (
            "Use the reference image for the 3D armadillo character's exact design, round black "
            "glasses, red neckerchief, and patched brown overalls, and the reference video for the "
            "exact Pixar-like 3D CGI rendering quality, 24fps fluid character animation, natural warm "
            "sunlight, and lush green daisy hilltop environment."
        )

    return (
        f"{ref_clause} "
        f"{CHARACTER_ANCHOR_3D} {scene['visual_prompt']} "
        f"Throughout the entire {clip_sec} seconds, the 3D armadillo talks continuously from "
        "start to finish without pausing, moving his mouth clearly and expressively for every word "
        f"in energetic Brazilian Portuguese: '{scene['narration']}' "
        "Upbeat cartoon male narrator voice."
    )


def generate_tts_and_music(config: dict, audio_dir: Path) -> dict:
    from google import genai

    audio_dir.mkdir(parents=True, exist_ok=True)
    voice = config.get("voice", "Puck")
    scenes = config["scenes"]

    def _tts(scene: dict) -> dict:
        client = genai.Client(http_options={"api_version": "v1beta"})
        out_wav = audio_dir / f"{scene['id']}_tts.wav"
        print(f"[TTS] Gerando {scene['id']} ({voice})...")
        resp = client.interactions.create(
            model="gemini-3.8-flash-tts",
            input=[
                {
                    "type": "user_input",
                    "content": [
                        {
                            "type": "text",
                            "text": scene["narration"],
                            "annotations": [
                                {
                                    "type": "speech_metadata",
                                    "style": scene.get(
                                        "tts_style",
                                        "energetic, animated, friendly Brazilian Portuguese cartoon narrator",
                                    ),
                                }
                            ],
                        }
                    ],
                }
            ],
            response_format={"type": "audio"},
            generation_config={"speech_config": [{"voice": voice}]},
        )
        if not resp.output_audio or not resp.output_audio.data:
            raise RuntimeError(f"TTS sem áudio para {scene['id']}")
        out_wav.write_bytes(base64.b64decode(resp.output_audio.data))
        dur = get_wav_duration(out_wav)
        print(f"[TTS] OK {scene['id']} -> {dur:.2f}s")
        return {"id": scene["id"], "path": str(out_wav), "duration": dur}

    def _music() -> str | None:
        prompt = config.get("music_prompt")
        if not prompt:
            return None
        out_mp3 = audio_dir / "trilha_tatu_3d.mp3"
        print("[MUSIC] Gerando trilha com lyria-4...")
        try:
            client = genai.Client(http_options={"api_version": "v1beta", "timeout": 300_000})
            resp = client.interactions.create(
                model="lyria-4",
                input=prompt,
                response_format={"type": "audio"},
            )
            if resp.output_audio and resp.output_audio.data:
                out_mp3.write_bytes(base64.b64decode(resp.output_audio.data))
                print(f"[MUSIC] OK -> {out_mp3.name}")
                return str(out_mp3)
        except Exception as exc:
            print(f"[MUSIC] Aviso: {exc}")
        return None

    results = {}
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = {ex.submit(_tts, s): s["id"] for s in scenes}
        mfut = ex.submit(_music)
        for f in as_completed(futs):
            r = f.result()
            results[r["id"]] = r
        music_path = mfut.result()

    summary = {
        "scenes": [results[s["id"]] for s in scenes],
        "music_path": music_path,
    }
    (audio_dir / "audio_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return summary


def transcribe_words(config: dict, audio_summary: dict, audio_dir: Path) -> dict:
    from google import genai

    client = genai.Client(http_options={"api_version": "v1beta"})
    dur_map = {s["id"]: s["duration"] for s in audio_summary["scenes"]}
    out = {}

    for scene in config["scenes"]:
        cid = scene["id"]
        wav_path = audio_dir / f"{cid}_tts.wav"
        print(f"[TRANSCRIBE] Extraindo timestamps de {cid}...")
        b64 = base64.b64encode(wav_path.read_bytes()).decode("ascii")
        resp = client.interactions.create(
            model="gemini-transcribe-1",
            input=[{"type": "audio", "data": b64, "mime_type": "audio/wav"}],
            generation_config={
                "transcription_config": {
                    "mode": {"type": "verbatim", "timestamp_granularities": ["word"]}
                }
            },
        )
        words = []
        d = resp.model_dump() if hasattr(resp, "model_dump") else {}
        for step in d.get("steps", []) or []:
            if step.get("type") != "model_output":
                continue
            for content in step.get("content", []) or []:
                text = content.get("text") or ""
                for ann in content.get("annotations", []) or []:
                    if ann.get("type") == "word_info" or "start_offset" in ann:
                        start = ann.get("start_offset", "0s")
                        end = ann.get("end_offset", "0s")
                        wtxt = ann.get("text") or (
                            text[ann["start_index"] : ann["end_index"]]
                            if "start_index" in ann and "end_index" in ann
                            else ""
                        )
                        if isinstance(start, str) and start.endswith("s"):
                            start = float(start[:-1])
                        if isinstance(end, str) and end.endswith("s"):
                            end = float(end[:-1])
                        if wtxt.strip():
                            words.append(
                                {"word": wtxt.strip(), "start": float(start), "end": float(end)}
                            )
        print(f"[TRANSCRIBE] {cid}: {len(words)} palavras")
        out[cid] = {"duration": dur_map[cid], "words": words}

    (audio_dir / "word_timestamps.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return out


def build_video_jobs(
    config: dict,
    dur_map: dict[str, float],
    assets_dir: Path,
    silent_ref: Path,
    clips_dir: Path,
    work_dir: Path | None = None,
    dry_run: bool = False,
) -> list[dict]:
    jobs = []
    for scene in config["scenes"]:
        cid = scene["id"]
        scene_type = normalize_scene_type(scene)
        tts_dur = dur_map[cid]
        clip_sec = max(3, min(15, int(math.ceil(tts_dur + 0.4))))

        job = {
            "output": str(clips_dir / f"{cid}.mp4"),
            "model": "gemini-omni-1.2-flash",
            "aspect_ratio": config.get("aspect_ratio", "9:16"),
            "resolution": config.get("resolution", "720p"),
            "duration": clip_sec,
        }

        if scene_type == "broll":
            custom_images = []
            for img in scene.get("ref_images", []) or []:
                p = Path(img)
                if not p.exists():
                    raise FileNotFoundError(
                        f"Imagem de referência temática não encontrada na cena '{cid}': {p}"
                    )
                custom_images.append(str(p.resolve()))
            if custom_images:
                job["image"] = custom_images

            custom_vref = scene.get("video_reference")
            if custom_vref:
                vref_path = Path(custom_vref)
                if not vref_path.exists():
                    raise FileNotFoundError(
                        f"Vídeo-referência temático não encontrado na cena '{cid}': {vref_path}"
                    )
                if not dry_run and work_dir is not None:
                    vref_path = prepare_silent_motion_ref(vref_path, work_dir)
                job["video_reference"] = str(vref_path.resolve())

            job["prompt"] = build_scene_prompt(
                scene,
                clip_sec,
                has_extra_ref=False,
                scene_type="broll",
                has_custom_refs=bool(custom_images),
            )
        else:
            pose = scene.get("pose", "explicando")
            ref_extra = scene.get("ref_extra", "neutro" if pose != "neutro" else None)

            images = [str(resolve_3d_pose_path(pose, assets_dir))]
            if ref_extra and ref_extra != pose:
                images.append(str(resolve_3d_pose_path(ref_extra, assets_dir)))

            job["image"] = images
            job["video_reference"] = str(silent_ref)
            job["prompt"] = build_scene_prompt(
                scene,
                clip_sec,
                has_extra_ref=len(images) > 1,
                scene_type="tatu",
            )

        jobs.append(job)
    return jobs


def generate_videos(
    config: dict,
    audio_summary: dict,
    assets_dir: Path,
    motion_ref: Path,
    omni_script: Path,
    work_dir: Path,
    concurrency: int,
):
    clips_dir = work_dir / "clips_3d_9x16"
    clips_dir.mkdir(parents=True, exist_ok=True)
    has_tatu = any(normalize_scene_type(s) == "tatu" for s in config["scenes"])
    silent_ref = prepare_silent_motion_ref(motion_ref, work_dir) if has_tatu else motion_ref
    dur_map = {s["id"]: s["duration"] for s in audio_summary["scenes"]}

    jobs = build_video_jobs(
        config, dur_map, assets_dir, silent_ref, clips_dir, work_dir=work_dir, dry_run=False
    )
    jobs_path = work_dir / "jobs_3d_9x16.json"
    jobs_path.write_text(json.dumps(jobs, indent=2, ensure_ascii=False), encoding="utf-8")
    run(
        [
            sys.executable,
            str(omni_script),
            "--batch",
            str(jobs_path),
            "--concurrency",
            str(concurrency),
        ]
    )


def detect_speech_bounds(video_path: Path, total_dur: float) -> tuple[float, float]:
    proc = subprocess.run(
        [
            "ffmpeg",
            "-i",
            str(video_path),
            "-af",
            "silencedetect=noise=-32dB:d=0.25",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
    )
    starts = [float(m) for m in re.findall(r"silence_start:\s*([0-9.]+)", proc.stderr)]
    ends = [float(m) for m in re.findall(r"silence_end:\s*([0-9.]+)", proc.stderr)]

    speech_start = min(ends[0], total_dur * 0.3) if (starts and starts[0] < 0.25 and ends) else 0.0
    speech_end = total_dur
    if starts and (len(starts) > len(ends) or (ends and starts[-1] > ends[-1])):
        if starts[-1] > speech_start + 1.5:
            speech_end = starts[-1]
    return round(speech_start, 3), round(speech_end, 3)


def format_ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    cs = min(99, int(round((sec - int(sec)) * 100)))
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def build_shorts_ass(timeline_words: list[dict], ass_path: Path):
    header = """[Script Info]
Title: Tatu Shorts 3D 9x16
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Shorts,Impact,62,&H00FFFFFF,&H0000FFFF,&H00000000,&H80000000,0,0,0,0,100,100,1,0,1,5,3,2,40,40,245,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    chunks, cur, cur_len = [], [], 0
    for w in timeline_words:
        txt = w["word"]
        if cur and (len(cur) >= 3 or cur_len + len(txt) + 1 > 17):
            chunks.append(cur)
            cur, cur_len = [], 0
        cur.append(w)
        cur_len += len(txt) + 1
        if txt.endswith((".", "!", "?", ":", ",")) and len(cur) >= 2:
            chunks.append(cur)
            cur, cur_len = [], 0
    if cur:
        chunks.append(cur)

    lines = []
    for chunk in chunks:
        chunk_end = chunk[-1]["end"]
        for i, active_w in enumerate(chunk):
            w_start = active_w["start"]
            w_end = chunk[i + 1]["start"] if i + 1 < len(chunk) else chunk_end
            if w_end <= w_start + 0.04:
                w_end = w_start + 0.08
            parts = []
            for j, w in enumerate(chunk):
                wu = w["word"].upper()
                if j == i:
                    parts.append(
                        r"{\c&H0033E0FF&\fscx108\fscy108}" + wu + r"{\c&H00FFFFFF&\fscx100\fscy100}"
                    )
                else:
                    parts.append(wu)
            lines.append(
                f"Dialogue: 0,{format_ass_time(w_start)},{format_ass_time(w_end)},Shorts,,0,0,0,,{' '.join(parts)}"
            )

    ass_path.write_text(header + "\n".join(lines) + "\n", encoding="utf-8")


def assemble_final(
    config: dict,
    audio_summary: dict,
    ts_data: dict,
    work_dir: Path,
    final_out: Path,
):
    clips_dir = work_dir / "clips_3d_9x16"
    asm_dir = work_dir / "assembled_3d_9x16"
    asm_dir.mkdir(parents=True, exist_ok=True)
    dur_map = {s["id"]: s for s in audio_summary["scenes"]}
    music_path = Path(audio_summary["music_path"]) if audio_summary.get("music_path") else None

    segments, timeline_words, cursor = [], [], 0.0
    scenes = config["scenes"]

    for idx, scene in enumerate(scenes):
        cid = scene["id"]
        clip_path = clips_dir / f"{cid}.mp4"
        tts_info = dur_map[cid]
        tts_path = Path(tts_info["path"])
        tts_dur = tts_info["duration"]
        clip_dur = ffprobe_duration(clip_path)
        words = ts_data[cid]["words"]

        scene_type = normalize_scene_type(scene)
        default_pad = 0.18 if idx == len(scenes) - 1 else 0.30
        pad = float(scene.get("pad_after_sec", default_pad))
        target_dur = round(tts_dur + pad, 3)

        if scene_type == "broll":
            # Animação 3D temática em tela cheia (voice-over): sem corte de abertura de boca
            trim_start = 0.0
            avail = max(1.0, clip_dur)
            pts_scale = max(0.75, min(1.35, target_dur / avail))
        else:
            v_start, v_end = detect_speech_bounds(clip_path, clip_dur)
            v_active = max(1.0, v_end - v_start)
            tts_first = words[0]["start"] if words else 0.0
            tts_last = words[-1]["end"] if words else tts_dur
            tts_active = max(1.0, tts_last - tts_first)

            trim_start = max(0.0, round(v_start - tts_first, 3))
            avail = max(1.0, clip_dur - trim_start)
            pts_scale = max(0.80, min(1.25, tts_active / v_active))
            if avail * pts_scale < target_dur:
                pts_scale = min(1.30, target_dur / avail)

        seg_out = asm_dir / f"{cid}_dubbed.mp4"
        run(
            [
                "ffmpeg",
                "-y",
                "-ss",
                f"{trim_start:.3f}",
                "-i",
                str(clip_path),
                "-i",
                str(tts_path),
                "-t",
                f"{target_dur:.3f}",
                "-filter_complex",
                f"[0:v]setpts={pts_scale:.4f}*PTS,scale=720:1280:force_original_aspect_ratio=decrease,"
                f"pad=720:1280:(ow-iw)/2:(oh-ih)/2,fps=24,setsar=1[v];"
                f"[1:a]aresample=48000,aformat=channel_layouts=stereo,"
                f"apad=whole_dur={target_dur:.3f},atrim=0:{target_dur:.3f},volume=1.15[a]",
                "-map",
                "[v]",
                "-map",
                "[a]",
                "-c:v",
                "libx264",
                "-preset",
                "medium",
                "-crf",
                "18",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                str(seg_out),
            ]
        )
        segments.append(seg_out)
        for w in words:
            timeline_words.append(
                {
                    "word": w["word"],
                    "start": round(cursor + w["start"], 3),
                    "end": round(cursor + w["end"], 3),
                }
            )
        cursor += ffprobe_duration(seg_out)

    concat_list = asm_dir / "concat.txt"
    concat_list.write_text(
        "\n".join(f"file '{p.as_posix()}'" for p in segments), encoding="utf-8"
    )
    concat_mp4 = asm_dir / "concat.mp4"
    run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_list),
            "-c",
            "copy",
            str(concat_mp4),
        ]
    )

    final_dur = ffprobe_duration(concat_mp4)
    ass_path = asm_dir / "shorts_captions.ass"
    build_shorts_ass(timeline_words, ass_path)
    ass_escaped = ass_path.as_posix().replace(":", r"\:")

    final_out.parent.mkdir(parents=True, exist_ok=True)
    if music_path and music_path.exists():
        fade_start = max(0.0, round(final_dur - 1.5, 3))
        run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(concat_mp4),
                "-stream_loop",
                "-1",
                "-i",
                str(music_path),
                "-t",
                f"{final_dur:.3f}",
                "-filter_complex",
                f"[0:v]ass='{ass_escaped}'[vsub];"
                f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{final_dur:.3f},"
                f"volume=-18dB,afade=t=in:st=0:d=0.6,afade=t=out:st={fade_start}:d=1.5[bg];"
                f"[0:a][bg]amix=inputs=2:duration=first:dropout_transition=2:normalize=0[mix]",
                "-map",
                "[vsub]",
                "-map",
                "[mix]",
                "-c:v",
                "libx264",
                "-preset",
                "medium",
                "-crf",
                "18",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-movflags",
                "+faststart",
                str(final_out),
            ]
        )
    else:
        run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(concat_mp4),
                "-vf",
                f"ass='{ass_escaped}'",
                "-c:v",
                "libx264",
                "-preset",
                "medium",
                "-crf",
                "18",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "copy",
                "-movflags",
                "+faststart",
                str(final_out),
            ]
        )

    total_frames = max(12, int(final_dur * 24))
    picks = [int(total_frames * (i + 0.5) / 6) for i in range(6)]
    select_expr = "+".join(f"eq(n,{p})" for p in picks)
    contact = work_dir / "contact_sheet_3d_9x16.png"
    run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(final_out),
            "-vf",
            f"select='{select_expr}',scale=270:480,tile=3x2",
            "-vsync",
            "vfr",
            str(contact),
        ]
    )
    print(f"\n[DONE] Video 3D final pronto: {final_out} ({final_out.stat().st_size} bytes)")
    print(f"[DONE] Folha de contato: {contact}")


def run_dry_run(config: dict, assets_dir: Path, motion_ref: Path, omni_script: Path, work_dir: Path):
    print("=== DRY-RUN: Validacao do Pipeline Tatu 3D Shorts (Alternancia Tatu + B-Roll 3D) ===")
    scene_types = [normalize_scene_type(s) for s in config["scenes"]]
    tatu_count = sum(1 for t in scene_types if t == "tatu")
    broll_count = sum(1 for t in scene_types if t == "broll")

    if tatu_count > 0:
        if not motion_ref.exists():
            raise FileNotFoundError(f"Motion ref 3D não encontrado: {motion_ref}")
        audio_flag = has_audio_stream(motion_ref)
        print(f"[OK] Motion ref 3D: {motion_ref} (audio={'SIM -> sera removido' if audio_flag else 'NAO (silencioso)'})")
    if not omni_script.exists():
        print(f"[AVISO] Script Omni Flash não encontrado no caminho padrão: {omni_script}")

    print(
        f"[OK] Voz TTS: {config.get('voice', 'Puck')} | Cenas: {len(config['scenes'])} "
        f"(tatu={tatu_count}, broll={broll_count})"
    )
    if tatu_count > 0 and broll_count == 0:
        print(
            "[DICA] Todas as cenas estao como 'tatu'. Considere alternar cenas '\"type\": \"broll\"' "
            "para animacoes 3D tematicas em tela cheia (padrao default.mp4)."
        )

    est_durs = {}
    for s in config["scenes"]:
        words_count = len(s["narration"].split())
        est_durs[s["id"]] = max(3.0, round(words_count / 2.6, 1))

    jobs = build_video_jobs(
        config, est_durs, assets_dir, motion_ref, work_dir / "clips_3d_9x16", dry_run=True
    )
    for scene, j in zip(config["scenes"], jobs):
        stype = normalize_scene_type(scene)
        tag = "B-ROLL 3D" if stype == "broll" else "TATU 3D"
        print(
            f"\n--- [{tag}] {Path(j['output']).name} "
            f"({j['duration']}s est., {j['resolution']} {j['aspect_ratio']}) ---"
        )
        print("  Imagens 3D:", j.get("image", "(nenhuma - text-to-video 3D puro)"))
        print("  Video Ref :", j.get("video_reference", "(nenhum - evita contaminar com o Tatu)"))
        print("  Prompt    :", j["prompt"][:280] + "...")
    print("\n[DRY-RUN OK] Todos os assets 3D, tipos de cena, poses e prompts foram validados sem chamar a API.")


def main():
    parser = argparse.ArgumentParser(
        description="Gera um YouTube Short 3D (9:16) completo do Tatu a partir de um roteiro JSON."
    )
    parser.add_argument("--roteiro", required=True, help="Caminho para o arquivo roteiro_3d.json")
    parser.add_argument("--work-dir", default="./tatu_short_3d_build", help="Pasta de trabalho")
    parser.add_argument("--out", default="./tatu_short_3d_9x16.mp4", help="Arquivo MP4 final")
    parser.add_argument(
        "--assets-dir",
        default=str(DEFAULT_THUMB_3D_ASSETS),
        help="Pasta com os renders 3D oficiais do Tatu (chocado.png, explicando.png, neutro.png...)",
    )
    parser.add_argument(
        "--motion-ref",
        default=str(DEFAULT_MOTION_REF),
        help="Vídeo-referência 3D (áudio é removido automaticamente se existir)",
    )
    parser.add_argument(
        "--omni-script", default=str(DEFAULT_OMNI_SCRIPT), help="Caminho para generate_video.py"
    )
    parser.add_argument("--concurrency", type=int, default=3, help="Clipes gerados em paralelo")
    parser.add_argument("--skip-audio", action="store_true", help="Reutiliza audio/ existente")
    parser.add_argument("--skip-video", action="store_true", help="Reutiliza clips_3d_9x16/ existentes")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Valida roteiro, assets 3D e prompts sem gastar créditos da API",
    )
    args = parser.parse_args()

    config = json.loads(Path(args.roteiro).read_text(encoding="utf-8"))
    work_dir = Path(args.work_dir).resolve()
    assets_dir = Path(args.assets_dir)
    motion_ref = Path(args.motion_ref)
    omni_script = Path(args.omni_script)

    if args.dry_run:
        run_dry_run(config, assets_dir, motion_ref, omni_script, work_dir)
        return

    audio_dir = work_dir / "audio"
    work_dir.mkdir(parents=True, exist_ok=True)

    if args.skip_audio and (audio_dir / "audio_summary.json").exists():
        audio_summary = json.loads((audio_dir / "audio_summary.json").read_text(encoding="utf-8"))
        ts_data = json.loads((audio_dir / "word_timestamps.json").read_text(encoding="utf-8"))
    else:
        audio_summary = generate_tts_and_music(config, audio_dir)
        ts_data = transcribe_words(config, audio_summary, audio_dir)

    if not args.skip_video:
        generate_videos(
            config,
            audio_summary,
            assets_dir,
            motion_ref,
            omni_script,
            work_dir,
            args.concurrency,
        )

    assemble_final(config, audio_summary, ts_data, work_dir, Path(args.out).resolve())


if __name__ == "__main__":
    main()
