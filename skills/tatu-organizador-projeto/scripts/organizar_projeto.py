#!/usr/bin/env python3
"""Organizador de projetos de vídeos do Tatu por pasta de tema (kebab-case).

Subcomandos:
  - init:     cria a pasta do tema e subpastas padrão e retorna os caminhos em JSON.
  - organize: move arquivos gerados (explícitos ou encontrados na raiz) para dentro da pasta do tema.
  - audit:    verifica entregáveis presentes e lista o conteúdo da pasta do tema em JSON.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import unicodedata
from pathlib import Path


def slugify_tema(tema: str) -> str:
    """Converte um tema em PT-BR para slug kebab-case limpo (ex.: 'como-surge-a-neve')."""
    normalized = unicodedata.normalize("NFKD", tema.strip())
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii").lower()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_text).strip("-")
    if not slug:
        raise ValueError(f"Não foi possível gerar um slug válido a partir do tema: {tema!r}")
    return slug[:64].strip("-")


def resolve_projects_root(base_dir: Path, projects_dir: str = "projects") -> Path:
    p = Path(projects_dir)
    return p.resolve() if p.is_absolute() else (base_dir / p).resolve()


def build_layout(base_dir: Path, slug: str, projects_dir: str = "projects") -> dict[str, str]:
    projects_root = resolve_projects_root(base_dir, projects_dir)
    project_dir = (projects_root / slug).resolve()
    return {
        "slug": slug,
        "projects_root": str(projects_root),
        "project_dir": str(project_dir),
        "roteiro_md": str(project_dir / "roteiro.md"),
        "roteiro_3d_json": str(project_dir / "roteiro_3d.json"),
        "video_out": str(project_dir / f"{slug}_9x16.mp4"),
        "work_dir": str(project_dir / "work_3d"),
        "thumbnail_out": str(project_dir / "thumbnail_9x16.png"),
        "extras_dir": str(project_dir / "extras"),
    }


def ensure_dirs(layout: dict[str, str]) -> None:
    Path(layout["project_dir"]).mkdir(parents=True, exist_ok=True)
    Path(layout["work_dir"]).mkdir(parents=True, exist_ok=True)
    Path(layout["extras_dir"]).mkdir(parents=True, exist_ok=True)


def unique_dest(dest: Path) -> Path:
    if not dest.exists():
        return dest
    stem = dest.stem
    suffix = dest.suffix
    parent = dest.parent
    idx = 2
    while True:
        candidate = parent / f"{stem}_v{idx}{suffix}"
        if not candidate.exists():
            return candidate
        idx += 1


def classify_target(src: Path, layout: dict[str, str]) -> Path:
    name_lower = src.name.lower()
    ext = src.suffix.lower()
    project_dir = Path(layout["project_dir"])
    work_dir = Path(layout["work_dir"])
    extras_dir = Path(layout["extras_dir"])

    if ext == ".md" and "roteiro" in name_lower:
        target = Path(layout["roteiro_md"])
        return target if not target.exists() else unique_dest(extras_dir / src.name)

    if ext == ".json" and "roteiro" in name_lower:
        target = Path(layout["roteiro_3d_json"])
        return target if not target.exists() else unique_dest(extras_dir / src.name)

    if ext in {".wav", ".mp3", ".ass", ".srt"} or any(
        token in name_lower for token in ("contact_sheet", "cena_", "scene_", "broll_", "tts_", "bgm_")
    ):
        return unique_dest(work_dir / src.name)

    if ext == ".mp4":
        target = Path(layout["video_out"])
        return target if not target.exists() else unique_dest(extras_dir / src.name)

    if ext in {".png", ".jpg", ".jpeg", ".webp"} and any(
        token in name_lower for token in ("thumb", "tumb", "capa", "miniatura")
    ):
        target = project_dir / f"thumbnail_9x16{ext}"
        return target if not target.exists() else unique_dest(extras_dir / src.name)

    return unique_dest(extras_dir / src.name)


def cmd_init(args: argparse.Namespace) -> int:
    slug = slugify_tema(args.tema)
    base_dir = Path(args.base_dir).resolve()
    layout = build_layout(base_dir, slug, args.projects_dir)
    ensure_dirs(layout)
    print(json.dumps({"action": "init", "status": "ok", **layout}, ensure_ascii=False, indent=2))
    return 0


def cmd_organize(args: argparse.Namespace) -> int:
    slug = slugify_tema(args.tema)
    base_dir = Path(args.base_dir).resolve()
    layout = build_layout(base_dir, slug, args.projects_dir)
    projects_root = Path(layout["projects_root"])
    project_dir = Path(layout["project_dir"])

    if not args.dry_run:
        ensure_dirs(layout)

    candidates: list[Path] = []
    for raw in args.files or []:
        p = Path(raw).resolve()
        if p.exists() and p.is_file():
            candidates.append(p)

    if args.scan_root:
        slug_under = slug.replace("-", "_")
        scan_dirs = [base_dir]
        if projects_root.exists() and projects_root != base_dir:
            scan_dirs.append(projects_root)
        for scan_dir in scan_dirs:
            for item in scan_dir.iterdir():
                if not item.is_file():
                    continue
                low = item.name.lower()
                if slug in low or slug_under in low:
                    candidates.append(item.resolve())

    # Deduplica mantendo a ordem e ignora arquivos que já estão dentro da pasta do tema
    seen: set[Path] = set()
    moved: list[dict[str, str]] = []
    skipped: list[dict[str, str]] = []

    for src in candidates:
        if src in seen:
            continue
        seen.add(src)
        try:
            src.relative_to(project_dir)
            skipped.append({"source": str(src), "reason": "already_inside_project_dir"})
            continue
        except ValueError:
            pass

        dest = classify_target(src, layout)
        if not args.dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dest))
        moved.append({"source": str(src), "destination": str(dest)})

    print(
        json.dumps(
            {
                "action": "organize",
                "dry_run": bool(args.dry_run),
                "slug": slug,
                "project_dir": str(project_dir),
                "moved_count": len(moved),
                "moved": moved,
                "skipped": skipped,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


def cmd_audit(args: argparse.Namespace) -> int:
    slug = slugify_tema(args.tema)
    base_dir = Path(args.base_dir).resolve()
    layout = build_layout(base_dir, slug, args.projects_dir)
    project_dir = Path(layout["project_dir"])

    deliverables = {}
    for key in ("roteiro_md", "roteiro_3d_json", "video_out", "thumbnail_out"):
        path = Path(layout[key])
        deliverables[key] = {
            "path": str(path),
            "exists": path.exists(),
            "size_bytes": path.stat().st_size if path.exists() else 0,
        }

    all_files: list[str] = []
    if project_dir.exists():
        for p in sorted(project_dir.rglob("*")):
            if p.is_file():
                all_files.append(str(p.relative_to(project_dir)))

    all_present = all(d["exists"] for d in deliverables.values())
    print(
        json.dumps(
            {
                "action": "audit",
                "slug": slug,
                "project_dir": str(project_dir),
                "all_deliverables_present": all_present,
                "deliverables": deliverables,
                "total_files": len(all_files),
                "files": all_files,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Organiza os arquivos de um vídeo do Tatu dentro de uma pasta com o nome do tema."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Cria a pasta do tema em projects/ e retorna os caminhos oficiais.")
    p_init.add_argument("--tema", required=True, help="Tema do vídeo (ex.: 'Como surge a neve?').")
    p_init.add_argument("--base-dir", default=".", help="Diretório raiz do workspace.")
    p_init.add_argument("--projects-dir", default="projects", help="Subpasta onde os projetos são salvos (padrão: projects).")
    p_init.set_defaults(func=cmd_init)

    p_org = sub.add_parser("organize", help="Move arquivos gerados para dentro da pasta do tema em projects/.")
    p_org.add_argument("--tema", required=True, help="Tema do vídeo.")
    p_org.add_argument("--base-dir", default=".", help="Diretório raiz do workspace.")
    p_org.add_argument("--projects-dir", default="projects", help="Subpasta onde os projetos são salvos (padrão: projects).")
    p_org.add_argument("--files", nargs="*", default=[], help="Lista de arquivos soltos para mover.")
    p_org.add_argument(
        "--scan-root",
        action="store_true",
        help="Procura na raiz do workspace e em projects/ arquivos que contenham o slug do tema e move para a pasta.",
    )
    p_org.add_argument("--dry-run", action="store_true", help="Mostra o que seria movido sem mover.")
    p_org.set_defaults(func=cmd_organize)

    p_audit = sub.add_parser("audit", help="Audita os entregáveis dentro da pasta do tema em projects/.")
    p_audit.add_argument("--tema", required=True, help="Tema do vídeo.")
    p_audit.add_argument("--base-dir", default=".", help="Diretório raiz do workspace.")
    p_audit.add_argument("--projects-dir", default="projects", help="Subpasta onde os projetos são salvos (padrão: projects).")
    p_audit.set_defaults(func=cmd_audit)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
