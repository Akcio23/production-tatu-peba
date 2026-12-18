---
name: tatu-organizador-projeto
description: >-
  Cria, padroniza e organiza todos os arquivos gerados para um vídeo do personagem Tatu dentro de
  uma única pasta com o nome do tema em kebab-case em projects/ (ex.: projects/como-surge-a-neve/),
  mantendo roteiro, JSON 3D, vídeo final, thumbnail, arquivos intermediários e extras sempre
  organizados. Use esta skill sempre que iniciar uma nova produção de vídeo do Tatu, antes ou
  depois de gerar roteiros, vídeos e thumbnails, ou quando o usuário pedir para organizar arquivos
  de um vídeo por tema.
---

# Tatu Organizador de Projeto — Pasta Única por Tema

Esta skill garante que **nenhum arquivo gerado fique solto na raiz do workspace**. Toda produção de vídeo do Tatu ganha sua própria pasta dentro de `projects/` com o nome do tema em `kebab-case` sem acentos (ex.: `"Como surge a neve?"` → `projects/como-surge-a-neve/`).

> **Script pronto desta skill:** [`scripts/organizar_projeto.py`](./scripts/organizar_projeto.py)

---

## Estrutura Padrão de Cada Pasta de Tema

```text
projects/<slug-do-tema>/             # Ex.: projects/como-surge-a-neve/
├── roteiro.md                       # Roteiro de 60s (skill roteiro-shorts)
├── roteiro_3d.json                  # Roteiro técnico 3D (skill tatu-format-video-3d)
├── <slug-do-tema>_9x16.mp4          # Vídeo 3D final 9:16 pronto para publicar
├── thumbnail_9x16.png               # Thumbnail 3D 9:16 final (skill tatu-thumbnail-shorts)
├── work_3d/                         # Intermediários do render (cenas, TTS, trilha, .ass, contact_sheet)
└── extras/                          # Qualquer outro arquivo gerado (v2, testes, rascunhos, logs)
```

---

## Como Usar

### 1. Inicializar a pasta de um novo tema (`init`)
Sempre rode `init` **antes** de gerar o roteiro, vídeo ou thumbnail. O comando cria a estrutura de diretórios e imprime em JSON os caminhos oficiais que as demais skills devem usar:

```powershell
python ".\skills\tatu-organizador-projeto\scripts\organizar_projeto.py" `
  init --tema "Como surge a neve?"
```

Saída JSON esperada:
- `slug`: `"como-surge-a-neve"`
- `projects_root`: caminho absoluto de `.\projects`
- `project_dir`: caminho absoluto de `.\projects\como-surge-a-neve`
- `roteiro_md`: `.\projects\como-surge-a-neve\roteiro.md`
- `roteiro_3d_json`: `.\projects\como-surge-a-neve\roteiro_3d.json`
- `video_out`: `.\projects\como-surge-a-neve\como-surge-a-neve_9x16.mp4`
- `work_dir`: `.\projects\como-surge-a-neve\work_3d`
- `thumbnail_out`: `.\projects\como-surge-a-neve\thumbnail_9x16.png`
- `extras_dir`: `.\projects\como-surge-a-neve\extras`

> **Regra de ouro:** passe esses caminhos exatos para `roteiro-shorts`, `tatu-format-video-3d` (`--roteiro`, `--work-dir`, `--out`) e `tatu-thumbnail-shorts` (`--out`).

---

### 2. Organizar arquivos soltos ou avulsos (`organize`)
Se algum arquivo foi gerado fora da pasta do tema (por exemplo na raiz do projeto ou em outra pasta temporária), mova tudo automaticamente para dentro da pasta do tema:

```powershell
# Validar primeiro sem mover nada (--dry-run):
python ".\skills\tatu-organizador-projeto\scripts\organizar_projeto.py" `
  organize --tema "Como surge a neve?" --files ".\roteiro.md" ".\thumb.png" ".\meu_video.mp4" --dry-run

# Mover de verdade:
python ".\skills\tatu-organizador-projeto\scripts\organizar_projeto.py" `
  organize --tema "Como surge a neve?" --files ".\roteiro.md" ".\thumb.png" ".\meu_video.mp4"
```

Também é possível varrer automaticamente arquivos soltos na raiz que contenham o slug do tema usando `--scan-root`:

```powershell
python ".\skills\tatu-organizador-projeto\scripts\organizar_projeto.py" `
  organize --tema "Como surge a neve?" --scan-root
```

**Regras de classificação automática do `organize`:**
- `.md` com `roteiro` no nome → `roteiro.md` (se já existir, vai para `extras/`)
- `.json` com `roteiro` no nome → `roteiro_3d.json` (se já existir, vai para `extras/`)
- `.mp4` (que não seja cena intermediária `cena_`/`scene_`) → `<slug>_9x16.mp4` (versões extras vão para `extras/`)
- `.png`/`.jpg`/`.jpeg`/`.webp` com `thumb`/`tumb`/`capa` no nome → `thumbnail_9x16.<ext>` (versões extras vão para `extras/`)
- `.wav`, `.mp3`, `.ass`, `.srt`, `contact_sheet*`, `cena_*`, `scene_*` → `work_3d/`
- Qualquer outro arquivo gerado → `extras/`

---

### 3. Auditar a pasta do projeto (`audit`)
Ao final da produção, execute `audit` para confirmar que todos os entregáveis principais existem e estão no lugar certo:

```powershell
python ".\skills\tatu-organizador-projeto\scripts\organizar_projeto.py" `
  audit --tema "Como surge a neve?"
```

O comando retorna um JSON indicando quais entregáveis obrigatórios (`roteiro_md`, `roteiro_3d_json`, `video_out`, `thumbnail_out`) foram encontrados, seus tamanhos e a listagem completa da pasta do tema.
