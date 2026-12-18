"""Etapa 1 do workflow Tatu Produção Completa:
1. Inicializa a pasta do tema em `projects/<slug-do-tema>/` via skill `tatu-organizador-projeto`.
2. Gera o roteiro de 60s via skill `roteiro-shorts` dentro de `projects/<slug-do-tema>/roteiro.md`.

Após esta etapa, o agente principal DEVE apresentar o roteiro ao usuário e aguardar
aprovação explícita antes de executar `etapa2_producao_3d.py`.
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
observacoes = args.get("observacoes", "").strip()
base_dir = Path(WORKSPACES[0] if WORKSPACES else os.getcwd()).resolve()
skills_dir = _resolve_skills_dir(base_dir)
organizador_script = str(skills_dir / "tatu-organizador-projeto" / "scripts" / "organizar_projeto.py")
roteiro_skill_md = _display_path(skills_dir / "roteiro-shorts" / "SKILL.md", base_dir)
roteiro_default_md = _display_path(skills_dir / "roteiro-shorts" / "roteiro-default.md", base_dir)

phase("1. Preparar pasta do tema")
proc = subprocess.run(
    [sys.executable, organizador_script, "init", "--tema", tema, "--base-dir", str(base_dir)],
    capture_output=True,
    text=True,
    check=True,
)
layout = json.loads(proc.stdout)
log(f"Pasta do tema preparada: {layout['project_dir']}")

phase("2. Gerar roteiro de 60s (roteiro-shorts)")
obs_block = f"\nObservações extras do usuário: {observacoes}" if observacoes else ""

roteiro_result = await agent(
    f"""Você é o roteirista oficial do personagem Tatu.
1. Leia obrigatoriamente `{roteiro_skill_md}` e `{roteiro_default_md}`.
2. Crie um roteiro de 60 segundos sobre o tema: "{tema}".{obs_block}
3. Salve o roteiro EXATAMENTE no formato de `roteiro-default.md` (sem explicações extras fora do roteiro) no arquivo:
   `{layout['roteiro_md']}`
4. NÃO crie arquivos fora de `{layout['project_dir']}`.
5. Sugira também um cenário 3D temático (`cenario_tema`) e um figurino temático (`figurino_tatu`) para o Tatu 3D (sem cenário fixo genérico, adaptado 100% ao tema).
6. Chame `finish` retornando o JSON estruturado.""",
    role="Roteirista do Tatu",
    schema={
        "type": "object",
        "properties": {
            "titulo": {"type": "string"},
            "roteiro_md": {"type": "string"},
            "cenario_tema": {"type": "string"},
            "figurino_tatu": {"type": "string"},
            "resumo_gancho": {"type": "string"},
        },
        "required": ["titulo", "roteiro_md", "cenario_tema", "figurino_tatu", "resumo_gancho"],
    },
)

log(f"Roteiro criado em: {roteiro_result['roteiro_md']}")
log(f"Cenário sugerido: {roteiro_result['cenario_tema']}")
log(f"Figurino sugerido: {roteiro_result['figurino_tatu']}")

print(
    json.dumps(
        {
            "status": "aguardando_aprovacao_roteiro",
            "layout": layout,
            "roteiro": roteiro_result,
        },
        ensure_ascii=False,
        indent=2,
    )
)
