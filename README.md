<div align="center">

# 🦔 Tatu Studio — Skills & Workflow de Produção de Shorts

**Ecossistema completo de skills do personagem Tatu para produzir YouTube Shorts, Reels e TikToks (9:16) do roteiro à thumbnail 3D — com aprovação humana obrigatória e organização automática.**

<p align="center">
  <img src="https://img.shields.io/badge/Workflow-2_Etapas_%2B_Aprovação_Humana-2563eb?style=flat-square" alt="Workflow em 2 etapas" />
  <img src="https://img.shields.io/badge/Formato-9%3A16_Shorts_%2F_Reels-ef4444?style=flat-square" alt="Formato 9:16" />
  <img src="https://img.shields.io/badge/Powered_by-Gemini_API_CLI-16a34a?style=flat-square" alt="Gemini API CLI" />
  <img src="https://img.shields.io/badge/Skills_do_Tatu-7_Skills-f59e0b?style=flat-square" alt="7 Skills do Tatu" />
</p>

[📦 Instalação](#-instalação-passo-a-passo) · [🚀 Workflow Completo (Como Utilizar)](#-workflow-completo-como-utilizar) · [🧰 Catálogo de Skills](#-catálogo-de-skills-do-tatu) · [📁 Estrutura de Projetos](#-estrutura-de-pastas-por-tema) · [🛠️ Uso Individual](#️-uso-individual-das-skills)

</div>

---

## 📦 Instalação Passo a Passo

Siga os 5 passos abaixo para deixar seu ambiente pronto para rodar tanto o **Workflow Completo (`tatu-producao-completa`)** quanto qualquer skill individual do Tatu.

### Passo 1 — Clonar o repositório (ou abrir a pasta no seu agente)

```powershell
git clone <URL-DO-SEU-REPOSITORIO>
cd explainer-video
```

> **Usando Google Antigravity?** Ao abrir esta pasta como workspace, todas as 7 skills do Tatu dentro de [`skills/`](skills/) são descobertas automaticamente pelo agente.

---

### Passo 2 — Instalar Python (>= 3.10) e o SDK `google-genai`

Verifique se o Python 3.10 ou superior está instalado e instale/atualize o SDK oficial do Google GenAI (necessário para os scripts de vídeo 3D, dublagem, transcrição e thumbnail):

```powershell
python --version
pip install -U google-genai
```

---

### Passo 3 — Instalar o FFmpeg (com `ffprobe`, `libass` e `libx264`)

O FFmpeg é responsável por sincronizar boca/áudio, mixar a trilha sonora, queimar as legendas Shorts (`.ass`) e gerar a folha de contato de QA.

- **Windows (PowerShell com Winget):**
  ```powershell
  winget install Gyan.FFmpeg
  ```
  *(Após instalar, feche e reabra o terminal para atualizar o `PATH`.)*

- **macOS (Homebrew):**
  ```bash
  brew install ffmpeg
  ```

- **Linux (Ubuntu / Debian):**
  ```bash
  sudo apt update && sudo apt install -y ffmpeg
  ```

Valide a instalação:
```powershell
ffmpeg -version
ffprobe -version
```

---

### Passo 4 — Instalar e autenticar a `gemini-api` CLI e a `GEMINI_API_KEY`

As skills do Tatu utilizam a **`gemini-api` CLI** e/ou a variável **`GEMINI_API_KEY`** (para os scripts Python do SDK).

1. **Instale a `gemini-api` CLI:**
   - **No Google Antigravity:** instale/ative o plugin oficial **`gemini-api`** pelo *Plugins Manager* (ele já disponibiliza a CLI e as skills oficiais da Gemini API).
   - **Via terminal (macOS / Linux):**
     ```bash
     curl -fsSL https://raw.githubusercontent.com/google-gemini/gemini-api-cli/main/scripts/install.sh | bash
     ```

2. **Configure sua chave de API do Gemini:**
   - **Via `gemini-api` CLI (salva no cofre do sistema):**
     ```powershell
     gemini-api configure --api-key "SUA_GEMINI_API_KEY"
     ```
   - **Via variável de ambiente (necessária também para os scripts Python):**
     - **Windows (PowerShell — sessão atual):**
       ```powershell
       $env:GEMINI_API_KEY = "SUA_GEMINI_API_KEY"
       ```
     - **Windows (permanente para o usuário):**
       ```powershell
       setx GEMINI_API_KEY "SUA_GEMINI_API_KEY"
       ```
     - **macOS / Linux:**
       ```bash
       export GEMINI_API_KEY="SUA_GEMINI_API_KEY"
       ```

3. **Confirme se a autenticação está ativa:**
   ```powershell
   gemini-api whoami
   ```
   > [!NOTE]
   > Se `GEMINI_API_KEY` estiver definida no ambiente, ela tem prioridade sobre a chave salva no cofre da CLI. Use `gemini-api whoami` sempre que quiser confirmar qual credencial está ativa.

---

### Passo 5 — Verificação Rápida (Custo Zero)

Antes de rodar sua primeira produção paga, execute este checklist rápido no terminal para confirmar que está tudo pronto:

```powershell
# 1. Conferir Python + SDK google-genai
python -c "import google.genai; print('google-genai OK')"

# 2. Conferir FFmpeg no PATH
ffmpeg -version | Select-Object -First 1

# 3. Conferir autenticação na Gemini API CLI
gemini-api whoami

# 4. Conferir o script organizador de projetos do Tatu
python ".\skills\tatu-organizador-projeto\scripts\organizar_projeto.py" --help
```

Se os 4 comandos responderem sem erro, você já pode seguir para o **[Workflow Completo](#-workflow-completo-como-utilizar)** abaixo!

---

## 🚀 Workflow Completo: Como Utilizar

A forma principal e recomendada de produzir um vídeo completo do personagem **Tatu** é através da skill orquestradora **[`tatu-producao-completa`](skills/tatu-producao-completa/SKILL.md)**, que coordena automaticamente o fluxo ponta a ponta via `run_workflow`.

O workflow foi desenhado em **2 etapas separadas por um Checkpoint Humano Obrigatório** — assim você sempre revisa e aprova o roteiro, o cenário e o figurino do Tatu **antes** de gastar créditos gerando vídeo 3D e thumbnail.

```mermaid
flowchart TD
    A["💬 Você informa o tema do Short"] --> B["⚙️ Etapa 1: etapa1_roteiro.py"]
    B --> B1["📁 Cria pasta projects/tema/ (tatu-organizador-projeto)"]
    B1 --> B2["📝 Gera roteiro.md de 60s + sugestões de cenário e figurino (roteiro-shorts)"]
    B2 --> C{"🛑 CHECKPOINT HUMANO OBRIGATÓRIO: Roteiro aprovado?"}
    C -- "Não / Ajustar" --> C1["✏️ Edita roteiro.md, cenário ou figurino"]
    C1 --> C
    C -- "Sim! Aprovado" --> D["🎬 Etapa 2: etapa2_producao_3d.py"]
    D --> D1["🎥 Gera Vídeo 3D 9:16 + Voz Puck + Trilha + Legendas + QA (tatu-format-video-3d)"]
    D1 --> D2["🖼️ Gera Thumbnail 3D 9:16 de alto CTR + QA Visual (tatu-thumbnail-shorts)"]
    D2 --> D3["🧹 Varre arquivos soltos e audita entregáveis (tatu-organizador-projeto)"]
    D3 --> E["✅ Tudo pronto e organizado em projects/tema/"]
```

### 1. Como acionar o Workflow (Jeito mais rápido)

Basta pedir ao agente usando a skill `tatu-producao-completa` e informar o tema desejado:

```text
Usando a skill tatu-producao-completa, produza um YouTube Short 3D completo sobre: "Como surge a neve?"
```

Se quiser adicionar instruções extras (tom, curiosidade específica, cenário ou figurino):

```text
Usando a skill tatu-producao-completa, produza um Short 3D sobre "Por que o céu é azul?" com o Tatu usando jaqueta de piloto e óculos aviador em cima de uma nuvem.
```

> **Quer testar o fluxo inteiro sem gastar créditos?**
> Peça para rodar a Etapa 2 em modo teste: *"Aprovado, pode rodar a Etapa 2 em modo `dry_run` primeiro."*

---

### 2. Passo a passo detalhado do Workflow

#### 🟢 Etapa 1 — Pasta do Tema + Roteiro de 60s
- **Script:** [`skills/tatu-producao-completa/scripts/etapa1_roteiro.py`](skills/tatu-producao-completa/scripts/etapa1_roteiro.py)
- **Parâmetros recebidos pelo `run_workflow`:**
  ```json
  {
    "tema": "Como surge a neve?",
    "observacoes": "Tom bem-humorado, explicar formação dos cristais de gelo de forma simples"
  }
  ```
- **O que o workflow faz automaticamente:**
  1. Chama `tatu-organizador-projeto` (`init`) e cria a pasta única `projects/como-surge-a-neve/` com a estrutura padronizada (`work_3d/`, `extras/`).
  2. Aciona o agente roteirista seguindo `roteiro-shorts` para criar `projects/como-surge-a-neve/roteiro.md` (tabela sincronizada de `0:00` a `1:00`, ~130–155 palavras faladas).
  3. Sugere automaticamente um **cenário 3D temático** (`cenario_tema`) e um **figurino temático** (`figurino_tatu`) para o Tatu 3D.

---

#### 🛑 Checkpoint Humano Obrigatório (Pausa para Aprovação)
Ao terminar a Etapa 1, **o workflow para obrigatoriamente** e o agente exibe o roteiro completo + cenário e figurino sugeridos no chat.

Nesse momento você decide:
- **Aprovar** e liberar a Etapa 2 para gerar o vídeo 3D e a thumbnail;
- **Pedir ajustes** em qualquer fala, cena, gancho, cenário ou figurino (o agente edita `roteiro.md` e pede confirmação novamente);
- **Validar antes com `dry_run: true`** para revisar prompts, JSON 3D e comandos sem consumir créditos da API.

> [!IMPORTANT]
> **Regra inviolável do workflow:** a Etapa 2 **nunca** é disparada sem a sua aprovação explícita do roteiro.

---

#### 🔵 Etapa 2 — Vídeo 3D → Thumbnail 3D → Organização e Auditoria
- **Script:** [`skills/tatu-producao-completa/scripts/etapa2_producao_3d.py`](skills/tatu-producao-completa/scripts/etapa2_producao_3d.py)
- **Parâmetros recebidos pelo `run_workflow`:**
  ```json
  {
    "tema": "Como surge a neve?",
    "cenario_tema": "Montanha nevada cinematográfica ao entardecer com flocos caindo",
    "figurino_tatu": "Casaco acolchoado de inverno, gorro de lã e cachecol vermelho",
    "dry_run": false
  }
  ```
- **O que o workflow executa em sequência:**
  1. **Vídeo 3D 9:16 ([`tatu-format-video-3d`](skills/tatu-format-video-3d/SKILL.md)):**
     - Converte `roteiro.md` em `projects/<slug>/roteiro_3d.json` alternando cenas `"type": "tatu"` (Tatu 3D falando para a câmera no cenário do tema) e `"type": "broll"` (animações 3D temáticas em tela cheia).
     - Gera dublagem PT-BR (`gemini-3.8-flash-tts`, voz `Puck`), clipes 3D (`gemini-omni-1.2-flash`), trilha instrumental (`lyria-4`) e legendas Shorts palavra por palavra (`gemini-transcribe-1` + FFmpeg/ASS).
     - Executa QA obrigatório: `ffprobe` (`720x1280`, `24 fps`, `h264`/`aac`) + folha de contato (`work_3d/contact_sheet_3d_9x16.png`).
  2. **Thumbnail 3D 9:16 ([`tatu-thumbnail-shorts`](skills/tatu-thumbnail-shorts/SKILL.md)):**
     - Combina múltiplos renders 3D oficiais (`resources/`) + referências de estilo com o mesmo cenário e figurino do vídeo.
     - Gera `projects/<slug>/thumbnail_9x16.png` (`2K`, PNG, `9:16`) via `gemini-nano-banana-3` respeitando as zonas seguras do YouTube Shorts e passa por QA visual obrigatório.
  3. **Organização e Auditoria Final ([`tatu-organizador-projeto`](skills/tatu-organizador-projeto/SKILL.md)):**
     - Executa `organize --scan-root` para garantir que nenhum arquivo ficou solto na raiz do workspace.
     - Executa `audit` para confirmar que todos os entregáveis obrigatórios existem dentro de `projects/<slug>/`.

---

### Modelos Gemini utilizados no ecossistema do Tatu

| Função | Modelo | Onde é usado |
| :--- | :--- | :--- |
| **Vídeo 3D / 2D (Tatu + B-roll)** | `gemini-omni-1.2-flash` | `tatu-format-video-3d`, `tatu-formart-video`, `tatu-animacao` |
| **Dublagem PT-BR (voz `Puck`)** | `gemini-3.8-flash-tts` | `tatu-format-video-3d`, `tatu-formart-video`, `tatu-animacao` |
| **Legendas palavra por palavra** | `gemini-transcribe-1` | `tatu-format-video-3d`, `tatu-formart-video` |
| **Trilha sonora instrumental** | `lyria-4` | `tatu-format-video-3d`, `tatu-formart-video`, `tatu-animacao` |
| **Thumbnails 3D & Poses** | `gemini-nano-banana-3` | `tatu-thumbnail-shorts`, `tatu-animacao` |

---

## 🧰 Catálogo de Skills do Tatu

Todas as skills estão localizadas na pasta [`skills/`](skills/):

| Skill | Papel no Ecossistema | Quando usar |
| :--- | :--- | :--- |
| ⭐ **[`tatu-producao-completa`](skills/tatu-producao-completa/SKILL.md)** | **Orquestrador do Workflow Completo** | Produzir um Short 3D completo do zero (pasta → roteiro → aprovação → vídeo 3D → thumbnail → auditoria). |
| 📝 **[`roteiro-shorts`](skills/roteiro-shorts/SKILL.md)** | **Roteirista de 60s** | Criar apenas o roteiro de 60 segundos com tabela sincronizada (`Tempo`, `Narração`, `Animação / Cena`). |
| 🎬 **[`tatu-format-video-3d`](skills/tatu-format-video-3d/SKILL.md)** | **Pipeline de Vídeo 3D (9:16)** | Gerar vídeos 3D estilo Pixar/Illumination com alternância Tatu + B-roll 3D, voz `Puck`, trilha e legendas Shorts. |
| 🖼️ **[`tatu-thumbnail-shorts`](skills/tatu-thumbnail-shorts/SKILL.md)** | **Thumbnail 3D de Alto CTR (9:16)** | Criar capas verticais combinando os 9 modelos 3D oficiais (`resources/`) respeitando zonas seguras do Shorts. |
| 📁 **[`tatu-organizador-projeto`](skills/tatu-organizador-projeto/SKILL.md)** | **Organizador & Auditor** | Inicializar `projects/<tema>/`, recolher arquivos soltos na raiz (`--scan-root`) e auditar entregáveis. |
| 🎨 **[`tatu-formart-video`](skills/tatu-formart-video/SKILL.md)** | **Pipeline de Vídeo 2D (9:16)** | Produzir Shorts no formato 2D clássico do Tatu com lip-sync contínuo, voz `Puck`, trilha e legendas. |
| ✨ **[`tatu-animacao`](skills/tatu-animacao/SKILL.md)** | **Animação 2D Avulsa (Gemini CLI)** | Gerar cenas isoladas (`16:9` ou `9:16`), novas expressões/poses ou testes rápidos via `gemini-api` CLI. |

---

## 📁 Estrutura de Pastas por Tema

Cada vídeo produzido pelo workflow fica isolado em sua própria pasta em `kebab-case` sem acentos dentro de `projects/`:

```text
projects/<slug-do-tema>/                 # Ex.: projects/como-surge-a-neve/
├── roteiro.md                           # Roteiro aprovado de 60s (roteiro-shorts)
├── roteiro_3d.json                      # Roteiro técnico de cenas 3D (tatu-format-video-3d)
├── <slug-do-tema>_9x16.mp4              # Vídeo 3D final 9:16 pronto para publicar
├── thumbnail_9x16.png                   # Thumbnail 3D 9:16 final (tatu-thumbnail-shorts)
├── work_3d/                             # Intermediários (cenas, WAVs TTS, trilha, .ass, contact_sheet)
└── extras/                              # Versões extras (v2), testes, rascunhos e logs
```

---

## 🛠️ Uso Individual das Skills

Caso prefira rodar alguma etapa isoladamente pelo terminal (PowerShell) sem disparar o workflow completo:

### Inicializar ou auditar a pasta de um tema
```powershell
# Criar estrutura padronizada do tema
python ".\skills\tatu-organizador-projeto\scripts\organizar_projeto.py" `
  init --tema "Como surge a neve?"

# Varrer arquivos soltos na raiz e auditar a pasta
python ".\skills\tatu-organizador-projeto\scripts\organizar_projeto.py" `
  organize --tema "Como surge a neve?" --scan-root

python ".\skills\tatu-organizador-projeto\scripts\organizar_projeto.py" `
  audit --tema "Como surge a neve?"
```

### Gerar um Vídeo 3D a partir de um `roteiro_3d.json`
```powershell
# 1) Validar primeiro sem gastar créditos (--dry-run)
python ".\skills\tatu-format-video-3d\scripts\build_tatu_short_3d.py" `
  --roteiro ".\projects\como-surge-a-neve\roteiro_3d.json" `
  --work-dir ".\projects\como-surge-a-neve\work_3d" `
  --out ".\projects\como-surge-a-neve\como-surge-a-neve_9x16.mp4" `
  --dry-run

# 2) Renderizar o vídeo 3D completo
python ".\skills\tatu-format-video-3d\scripts\build_tatu_short_3d.py" `
  --roteiro ".\projects\como-surge-a-neve\roteiro_3d.json" `
  --work-dir ".\projects\como-surge-a-neve\work_3d" `
  --out ".\projects\como-surge-a-neve\como-surge-a-neve_9x16.mp4"
```

> **Dica de economia:** use `--skip-audio` e/ou `--skip-video` para ajustar apenas legendas ou mixagem sem regerar etapas prontas.

### Gerar uma Thumbnail 3D 9:16
```powershell
# Validar prompt e referências sem gastar créditos (--dry-run)
python ".\skills\tatu-thumbnail-shorts\scripts\generate_thumbnail.py" `
  --tema "Como surge a neve?" `
  --cena "Montanha nevada dramática atrás do tatu com flocos de neve brilhantes caindo nos óculos" `
  --pose curioso `
  --ref-extra neutro `
  --titulo "COMO SURGE A NEVE?" `
  --out ".\projects\como-surge-a-neve\thumbnail_9x16.png" `
  --dry-run
```

> **Refinamento cirúrgico:** se quiser ajustar apenas um detalhe da thumbnail gerada (ex.: tamanho do texto ou iluminação), reutilize o `Interaction ID` retornado com `--previous-interaction-id "<ID>"` sem perder a composição aprovada.

### Teste rápido de voz ou cena via `gemini-api` CLI
```powershell
# Testar narração na voz oficial do Tatu (Puck)
gemini-api tts "Você já parou pra pensar como um floco de neve nasce lá nas nuvens?" `
  -m gemini-3.8-flash-tts -v Puck --out .\teste_voz_tatu.wav
```

---

<div align="center">
<sub>Produção organizada, roteiro aprovado antes de gastar créditos e Tatu 100% consistente em cada Short.</sub>
</div>
