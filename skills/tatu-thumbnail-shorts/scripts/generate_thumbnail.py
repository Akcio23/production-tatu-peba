#!/usr/bin/env python3
"""
Gerador de Thumbnails 3D para YouTube Shorts (9:16) do personagem Tatu.

Combina o modelo 3D oficial do personagem (pasta resources/) com o tema do vídeo
usando a Gemini API (google-genai SDK, modelo gemini-nano-banana-3).

Exemplos:
  # Validar prompt e referências sem gastar créditos:
  python generate_thumbnail.py --tema "Por que não neva no Brasil?" --pose chocado --titulo "NEVE NO BRASIL?!" --out ./thumb.png --dry-run

  # Gerar thumbnail 9:16 em 2K:
  python generate_thumbnail.py --tema "Por que sentimos cãibra?" --pose curioso --titulo "POR QUE DÁ CÃIBRA?" --out ./thumb_caibra.png

  # Iterar/ajustar uma thumbnail já gerada (multi-turn):
  python generate_thumbnail.py --previous-interaction-id "v1_..." --prompt-custom "Deixe o texto amarelo ainda maior e adicione mais neve nos óculos do tatu." --out ./thumb_v2.png
"""

from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
RESOURCES_DIR = SKILL_DIR / "resources"

POSE_DESCRIPTIONS = {
    "chocado": "shocked and wide-eyed with mouth open and arms thrown wide",
    "curioso": "curious and thoughtful with wide eyes and one finger resting on his snout",
    "explicando": "enthusiastic and smiling while explaining with his right index finger raised",
    "cetico": "skeptical and confident with arms crossed, half-closed eyes, and a smirk",
    "desconfiado": "suspicious and serious with furrowed brows, pointing firmly to the left",
    "neutro": "friendly, warm, and smiling with relaxed posture",
    "lado": "smiling in clean side-profile looking toward the subject on the left",
    "semi-costas": "seen in three-quarter rear view showing his banded shell while looking ahead",
    "costas": "seen from behind showing his banded shell, overall straps, and knotted red neckerchief",
}

CHARACTER_ANCHOR = (
    "The anthropomorphic armadillo character from the reference image(s), rendered in soft "
    "Pixar/Illumination-style 3D animation with tactile subsurface skin and matte textured fabrics: "
    "warm golden-ochre skin with subtle pebble scales on forearms, distinctive banded brown-and-ochre "
    "armored shell and striped tail, large pointy ears with peach-orange inner ears, thin round "
    "black-framed glasses, warm red neckerchief tied in a knot around the neck, beige short-sleeve "
    "shirt, and dark brown distressed canvas overalls with a leather chest pocket, brass buttons, "
    "and stitched square fabric patches on both knees."
)


def build_prompt(args: argparse.Namespace, ref_count: int) -> str:
    if args.prompt_custom:
        return args.prompt_custom.strip()

    pose_desc = POSE_DESCRIPTIONS.get(args.pose, "expressive and charismatic")
    aspect_label = (
        "Vertical 9:16 YouTube Shorts thumbnail"
        if args.aspect_ratio == "9:16"
        else f"{args.aspect_ratio} YouTube thumbnail"
    )

    ref_binding = (
        "Use the first reference image for the armadillo character's exact 3D design, outfit, "
        f"textures, and {pose_desc} expression"
    )
    if ref_count >= 2:
        ref_binding += (
            ", and use the second reference image to reinforce facial proportions, glasses, "
            "and overall details"
        )
    ref_binding += " (keep character identity 100% faithful)."

    scene_detail = (
        args.cena.strip()
        if args.cena
        else (
            f"Create one bold, iconic, immediately readable 3D visual scene directly representing "
            f'the video topic: "{args.tema.strip()}". Place the main thematic 3D element dynamically '
            f"behind and above the armadillo so the story is understood in half a second."
        )
    )

    if args.sem_texto or not args.titulo:
        text_block = (
            "No text, no letters, no numbers, no logos, and no watermarks anywhere in the image. "
            "Leave clean, uncluttered negative space in the top 22% of the frame for later title overlay."
        )
    else:
        titulo_clean = args.titulo.strip().upper()
        text_block = (
            f'Include bold, ultra-legible 3D YouTube Shorts title text in the top safe area '
            f'(top 8%-22% of the frame) reading "{titulo_clean}" in heavy uppercase Impact-style '
            f"white and bright yellow (#FFE033) lettering with thick black outline and subtle drop shadow. "
            f"Spell every Brazilian Portuguese word and accent with 100% accuracy."
        )

    safe_zone_block = (
        "Keep the bottom 20% and the far-right 15% edge free of text or crucial facial details "
        "to respect YouTube Shorts UI overlays."
        if args.aspect_ratio == "9:16"
        else "Keep the bottom-right corner free of text to respect YouTube duration badge overlay."
    )

    return (
        f"{aspect_label}, ultra-crisp stylized 3D animation (Pixar/Illumination quality), "
        f"high-contrast viral CTR composition.\n\n"
        f"SUBJECT: {ref_binding} {CHARACTER_ANCHOR} "
        f"Frame him in a dynamic medium close-up from the waist/chest up, positioned in the "
        f"lower-center to lower-left safe zone so his face and expression occupy a large share "
        f"of the frame and remain crystal clear on a small smartphone screen.\n\n"
        f"THEME & SCENE: {scene_detail}\n\n"
        f"LIGHTING & DEPTH: Dramatic cinematic lighting with a strong bright rim light separating "
        f"the armadillo's ears, round glasses, and shell from the background; rich color contrast "
        f"(vibrant cool or contrasting background tones against the character's warm golden-ochre palette); "
        f"shallow depth of field keeping the armadillo razor-sharp.\n\n"
        f"TEXT & SAFE ZONES: {text_block} {safe_zone_block}"
    )


def resolve_references(args: argparse.Namespace) -> list[Path]:
    refs: list[Path] = []
    if args.ref_files:
        for raw_path in args.ref_files:
            p = Path(raw_path).expanduser().resolve()
            if not p.is_file():
                raise FileNotFoundError(f"Arquivo de referência não encontrado: {p}")
            refs.append(p)
        return refs

    # Se for edição multi-turn sem pedir novas referências explícitas, não precisa reenviar
    if args.previous_interaction_id and not args.pose_explicit:
        return refs

    primary = RESOURCES_DIR / f"{args.pose}.png"
    if not primary.is_file():
        raise FileNotFoundError(
            f"Pose '{args.pose}' não encontrada em {primary}. "
            f"Poses disponíveis: {', '.join(sorted(POSE_DESCRIPTIONS))}"
        )
    refs.append(primary)

    if args.ref_extra and args.ref_extra != args.pose:
        extra = RESOURCES_DIR / f"{args.ref_extra}.png"
        if not extra.is_file():
            raise FileNotFoundError(f"Referência extra '{args.ref_extra}' não encontrada em {extra}.")
        refs.append(extra)

    return refs


def encode_image_block(path: Path) -> dict:
    mime_type, _ = mimetypes.guess_type(str(path))
    if not mime_type:
        mime_type = "image/png"
    data_b64 = base64.b64encode(path.read_bytes()).decode("utf-8")
    return {
        "type": "image",
        "mime_type": mime_type,
        "data": data_b64,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Gera thumbnails 3D para YouTube Shorts usando o modelo 3D do Tatu + tema do vídeo."
    )
    parser.add_argument("--tema", type=str, help="Tema do vídeo (ex.: 'Por que não neva no Brasil?').")
    parser.add_argument(
        "--cena",
        type=str,
        default="",
        help="Descrição visual detalhada do fundo/elementos 3D (opcional; complementa --tema).",
    )
    parser.add_argument(
        "--pose",
        type=str,
        choices=sorted(POSE_DESCRIPTIONS.keys()),
        default=None,
        help="Pose 3D do Tatu em resources/ (padrão: chocado).",
    )
    parser.add_argument(
        "--ref-extra",
        type=str,
        choices=sorted(POSE_DESCRIPTIONS.keys()),
        default=None,
        help="Segunda pose de referência opcional para reforçar consistência (ex.: neutro).",
    )
    parser.add_argument(
        "--ref-file",
        dest="ref_files",
        action="append",
        help="Caminho customizado para imagem(ns) de referência (pode repetir até 14x). Substitui --pose.",
    )
    parser.add_argument(
        "--titulo",
        type=str,
        default="",
        help="Texto curto opcional (2-4 palavras) no topo da thumbnail (ex.: 'NEVE NO BRASIL?!').",
    )
    parser.add_argument(
        "--sem-texto",
        action="store_true",
        help="Gera a thumbnail limpa sem texto (espaço negativo no topo para tipografia externa).",
    )
    parser.add_argument(
        "--prompt-custom",
        type=str,
        default="",
        help="Prompt totalmente customizado (ignora montagem automática de --tema/--cena/--titulo).",
    )
    parser.add_argument(
        "--aspect-ratio",
        type=str,
        default="9:16",
        choices=["9:16", "16:9", "4:5", "1:1", "3:4"],
        help="Proporção da thumbnail (padrão: 9:16 para YouTube Shorts).",
    )
    parser.add_argument(
        "--image-size",
        type=str,
        default="2K",
        choices=["1K", "2K", "4K"],
        help="Resolução da imagem gerada (padrão: 2K).",
    )
    parser.add_argument(
        "--mime-type",
        type=str,
        default="image/png",
        choices=["image/png", "image/jpeg"],
        help="Formato de saída (padrão: image/png).",
    )
    parser.add_argument(
        "--model",
        type=str,
        default="gemini-nano-banana-3",
        help="Modelo Gemini de imagem (padrão: gemini-nano-banana-3).",
    )
    parser.add_argument(
        "--thinking-level",
        type=str,
        default="medium",
        choices=["minimal", "medium", "high"],
        help="Nível de raciocínio visual do modelo (padrão: medium).",
    )
    parser.add_argument(
        "--previous-interaction-id",
        type=str,
        default=None,
        help="ID de interação anterior para refinar/editar a thumbnail em multi-turn.",
    )
    parser.add_argument(
        "--out",
        type=str,
        required=True,
        help="Caminho do arquivo de saída (ex.: ./thumb_short.png).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Valida entradas e imprime o prompt/payload sem chamar a API.",
    )
    parser.add_argument(
        "--json",
        dest="output_json",
        action="store_true",
        help="Imprime o resultado estruturado em JSON.",
    )

    args = parser.parse_args()
    args.pose_explicit = args.pose is not None
    if args.pose is None:
        args.pose = "chocado"

    if not args.prompt_custom and not args.tema:
        parser.error("Informe --tema ou --prompt-custom.")

    return args


def main() -> int:
    args = parse_args()

    try:
        refs = resolve_references(args)
    except FileNotFoundError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 2

    prompt = build_prompt(args, len(refs))
    out_path = Path(args.out).expanduser().resolve()

    preview_payload = {
        "model": args.model,
        "api_version": "v1beta",
        "references": [str(p) for p in refs],
        "previous_interaction_id": args.previous_interaction_id,
        "response_format": {
            "type": "image",
            "mime_type": args.mime_type,
            "aspect_ratio": args.aspect_ratio,
            "image_size": args.image_size,
        },
        "generation_config": {
            "thinking_level": args.thinking_level,
        },
        "out": str(out_path),
        "prompt": prompt,
    }

    if args.dry_run:
        if args.output_json:
            print(json.dumps(preview_payload, ensure_ascii=False, indent=2))
        else:
            print("=== DRY RUN (nenhuma chamada à API foi feita) ===")
            print(f"Modelo:      {args.model} (v1beta)")
            print(f"Proporção:   {args.aspect_ratio} | Tamanho: {args.image_size} | MIME: {args.mime_type}")
            print(f"Saída:       {out_path}")
            print(f"Referências: {len(refs)}")
            for idx, r in enumerate(refs, start=1):
                print(f"  [{idx}] {r} ({r.stat().st_size:,} bytes)")
            if args.previous_interaction_id:
                print(f"Multi-turn:  {args.previous_interaction_id}")
            print("\n--- PROMPT MONTADO ---")
            print(prompt)
        return 0

    if not os.environ.get("GEMINI_API_KEY"):
        print(
            "Erro: variável de ambiente GEMINI_API_KEY não configurada.",
            file=sys.stderr,
        )
        return 3

    try:
        from google import genai
    except ImportError:
        print(
            "Erro: pacote 'google-genai' não encontrado. Instale com: pip install -U google-genai",
            file=sys.stderr,
        )
        return 1

    input_blocks: list[dict] = [encode_image_block(p) for p in refs]
    input_blocks.append({"type": "text", "text": prompt})

    client = genai.Client(http_options={"api_version": "v1beta", "timeout": 300_000})

    kwargs = {
        "model": args.model,
        "input": input_blocks,
        "response_modalities": ["image"],
        "generation_config": {"thinking_level": args.thinking_level},
        "response_format": {
            "type": "image",
            "mime_type": args.mime_type,
            "aspect_ratio": args.aspect_ratio,
            "image_size": args.image_size,
        },
    }
    if args.previous_interaction_id:
        kwargs["previous_interaction_id"] = args.previous_interaction_id

    interaction = client.interactions.create(**kwargs)

    if not interaction.output_image or not interaction.output_image.data:
        print(
            f"Erro: o modelo não retornou imagem (status={getattr(interaction, 'status', 'unknown')}).",
            file=sys.stderr,
        )
        return 1

    out_path.parent.mkdir(parents=True, exist_ok=True)
    raw_bytes = base64.b64decode(interaction.output_image.data)
    out_path.write_bytes(raw_bytes)

    result = {
        "path": str(out_path),
        "size_bytes": len(raw_bytes),
        "mime_type": interaction.output_image.mime_type,
        "interaction_id": interaction.id,
        "model": args.model,
        "aspect_ratio": args.aspect_ratio,
        "image_size": args.image_size,
    }

    if args.output_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"Thumbnail gerada com sucesso: {out_path}")
        print(f"Tamanho: {len(raw_bytes):,} bytes | MIME: {result['mime_type']}")
        print(f"Interaction ID (para edições futuras): {interaction.id}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
