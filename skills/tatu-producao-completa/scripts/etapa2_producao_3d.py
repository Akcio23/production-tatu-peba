"""Etapa 2 do workflow Tatu Produção Completa (executar SOMENTE após aprovação do roteiro):
1. Vídeo 3D 9:16 via skill `tatu-format-video-3d` (tudo salvo dentro de `projects/<slug-do-tema>/`).
2. Thumbnail 3D 9:16 via skill `tatu-thumbnail-shorts` (salva dentro de `projects/<slug-do-tema>/`).
3. Organização e auditoria final via skill `tatu-organizador-projeto`.
"""

import json
import os
import subprocess
import sys
from pathlib import Path


def _resolve_skills_dir(base_dir: Path) -> Path:
    marker = Path("tatu-organizador-projeto") / "scripts" / "organizar_projeto.py"
    candidates: list[Path] = []

    script_file = globals().get("__file__")
    if script_file:
        candidates.append(Path(script_file).resolve().parents[2])

    candidates.extend(
        [
            base_dir / "skills",
            base_dir / "explainer-video" / "skills",
            base_dir / "production-tatu-peba" / "skills",
        ]
    )

    if base_dir.exists():
        for child in base_dir.iterdir():
            if child.is_dir():
                candidates.append(child / "skills")

    for candidate in candidates:
        if (candidate / marker).is_file():
            return candidate.resolve()

    raise FileNotFoundError(
        f"Pasta 'skills/' com '{marker}' não encontrada a partir de '{base_dir}'."
    )


def _display_path(target: Path, base_dir: Path) -> str:
    try:
        return target.relative_to(base_dir).as_posix()
    except ValueError:
        return target.as_posix()


tema = args["tema"]
cenario_tema = args.get("cenario_tema", "").strip()
figurino_tatu = args.get("figurino_tatu", "").strip()
dry_run = bool(args.get("dry_run", False))
base_dir = Path(WORKSPACES[0] if WORKSPACES else os.getcwd()).resolve()
skills_dir = _resolve_skills_dir(base_dir)

organizador_script = str(skills_dir / "tatu-organizador-projeto" / "scripts" / "organizar_projeto.py")
video_skill_md = _display_path(skills_dir / "tatu-format-video-3d" / "SKILL.md", base_dir)
video_examples_dir = _display_path(skills_dir / "tatu-format-video-3d" / "examples", base_dir)
video_build_script = _display_path(
    skills_dir / "tatu-format-video-3d" / "scripts" / "build_tatu_short_3d.py", base_dir
)
thumb_skill_md = _display_path(skills_dir / "tatu-thumbnail-shorts" / "SKILL.md", base_dir)
thumb_resources_dir = _display_path(skills_dir / "tatu-thumbnail-shorts" / "resources", base_dir)

phase("1. Confirmar pasta do tema e roteiro aprovado")
proc_init = subprocess.run(
    [sys.executable, organizador_script, "init", "--tema", tema, "--base-dir", str(base_dir)],
    capture_output=True,
    text=True,
    check=True,
)
layout = json.loads(proc_init.stdout)

if not os.path.exists(layout["roteiro_md"]):
    raise FileNotFoundError(
        f"Roteiro aprovado não encontrado em {layout['roteiro_md']}. Execute a Etapa 1 primeiro."
    )
log(f"Pasta do projeto: {layout['project_dir']}")
log(f"Modo dry_run: {dry_run}")

phase("2. Produzir Vídeo 3D 9:16 (tatu-format-video-3d)")
instrucao_video_exec = (
    "Execute APENAS o comando com `--dry-run` para validar JSON, assets e prompts sem gastar créditos."
    if dry_run
    else "Execute `--dry-run` primeiro para validar e, se estiver tudo certo, execute o render completo do vídeo 3D + validação obrigatória com `ffprobe` e inspeção visual do `contact_sheet_3d_9x16.png`."
)
cenario_hint = f"\nCenário temático aprovado: {cenario_tema}" if cenario_tema else ""
figurino_hint = f"\nFigurino temático aprovado: {figurino_tatu}" if figurino_tatu else ""

video_result = await agent(
    f"""Você é o diretor de produção 3D do personagem Tatu.
1. Leia obrigatoriamente `{video_skill_md}` e o roteiro aprovado em `{layout['roteiro_md']}`.
2. Converta o roteiro aprovado em um arquivo JSON 3D válido (seguindo os exemplos em `{video_examples_dir}/`) e salve EXATAMENTE em:
   `{layout['roteiro_3d_json']}`{cenario_hint}{figurino_hint}
   - Lembre-se da regra obrigatória: SEM cenário fixo genérico; adapte `theme_environment` e `tatu_outfit` 100% ao tema e alterne cenas `"type": "tatu"` e `"type": "broll"`.
3. Use o script `{video_build_script}` com:
   - `--roteiro "{layout['roteiro_3d_json']}"`
   - `--work-dir "{layout['work_dir']}"`
   - `--out "{layout['video_out']}"`
4. {instrucao_video_exec}
5. Garanta que TODOS os arquivos gerados fiquem dentro de `{layout['project_dir']}` (nada solto na raiz).
6. Chame `finish` retornando o JSON estruturado.""",
    role="Diretor de Vídeo 3D",
    schema={
        "type": "object",
        "properties": {
            "roteiro_3d_json": {"type": "string"},
            "video_out": {"type": "string"},
            "cenario_usado": {"type": "string"},
            "figurino_usado": {"type": "string"},
            "qa_ok": {"type": "boolean"},
            "notas_qa": {"type": "string"},
        },
        "required": [
            "roteiro_3d_json",
            "video_out",
            "cenario_usado",
            "figurino_usado",
            "qa_ok",
            "notas_qa",
        ],
    },
)
log(f"Vídeo 3D concluído (QA ok={video_result['qa_ok']}): {video_result['video_out']}")

phase("3. Gerar Thumbnail 3D 9:16 (tatu-thumbnail-shorts)")
instrucao_thumb_exec = (
    "Execute APENAS com `--dry-run` no `generate_thumbnail.py` para validar o prompt e as referências sem gastar créditos."
    if dry_run
    else "Execute `--dry-run` primeiro e depois gere a thumbnail final 9:16 (2K, PNG) usando `gemini-nano-banana-3` (via `generate_thumbnail.py` ou `gemini-api image`) e faça o QA visual obrigatório inspecionando a imagem gerada."
)

thumb_result = await agent(
    f"""Você é o designer de thumbnails 3D de alto CTR do personagem Tatu.
1. Leia obrigatoriamente `{thumb_skill_md}` e o roteiro aprovado em `{layout['roteiro_md']}`.
2. Crie uma thumbnail vertical 9:16 alinhada ao vídeo 3D recém-produzido:
   - Tema: "{tema}"
   - Cenário do vídeo: "{video_result['cenario_usado']}"
   - Figurino do Tatu: "{video_result['figurino_usado']}"
3. Regras obrigatórias:
   - Combine múltiplos modelos 3D de `{thumb_resources_dir}/` + referências de estilo (`img-reference/`, se disponível).
   - Varie a expressão facial (NÃO use `chocado` por padrão se o tema pedir `curioso`, `explicando`, `cetico`, etc.).
   - Inclua legenda curta de 2 a 4 palavras em 2 linhas no terço superior (1ª branca `#FFFFFF`, 2ª amarela `#FFE033`, contorno preto grosso) respeitando zonas seguras.
4. Salve a thumbnail EXATAMENTE em:
   `{layout['thumbnail_out']}`
5. {instrucao_thumb_exec}
6. NÃO deixe arquivos soltos fora de `{layout['project_dir']}`.
7. Chame `finish` retornando o JSON estruturado.""",
    role="Designer de Thumbnail 3D",
    schema={
        "type": "object",
        "properties": {
            "thumbnail_out": {"type": "string"},
            "pose_principal": {"type": "string"},
            "titulo_thumb": {"type": "string"},
            "qa_ok": {"type": "boolean"},
            "notas_qa": {"type": "string"},
        },
        "required": ["thumbnail_out", "pose_principal", "titulo_thumb", "qa_ok", "notas_qa"],
    },
)
log(
    f"Thumbnail concluída (pose={thumb_result['pose_principal']}, QA ok={thumb_result['qa_ok']}): "
    f"{thumb_result['thumbnail_out']}"
)

phase("4. Organizar e auditar pasta do tema (tatu-organizador-projeto)")
proc_org = subprocess.run(
    [
        sys.executable,
        organizador_script,
        "organize",
        "--tema",
        tema,
        "--base-dir",
        str(base_dir),
        "--scan-root",
    ],
    capture_output=True,
    text=True,
    check=True,
)
org_report = json.loads(proc_org.stdout)

proc_audit = subprocess.run(
    [sys.executable, organizador_script, "audit", "--tema", tema, "--base-dir", str(base_dir)],
    capture_output=True,
    text=True,
    check=True,
)
audit_report = json.loads(proc_audit.stdout)
log(
    f"Organização: {org_report['moved_count']} arquivo(s) movido(s) da raiz | "
    f"Total na pasta: {audit_report['total_files']} arquivo(s)"
)

print(
    json.dumps(
        {
            "status": "concluido_dry_run" if dry_run else "concluido",
            "layout": layout,
            "video": video_result,
            "thumbnail": thumb_result,
            "organize": org_report,
            "audit": audit_report,
        },
        ensure_ascii=False,
        indent=2,
    )
)
