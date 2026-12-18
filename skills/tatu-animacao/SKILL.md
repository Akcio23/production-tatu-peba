---
name: tatu-animacao
description: >-
  Workflow completo de animação generativa para o personagem Tatu (narrador explicativo
  bem-humorado de óculos redondos, lenço vermelho e macacão marrom remendado) usando
  a Gemini API CLI (gemini-api). Use esta skill sempre que o usuário pedir para animar
  o tatu, criar vídeos, cenas, Reels, Shorts ou explicações no YouTube com o tatu,
  gerar novas poses ou expressões mantendo consistência visual, ou produzir narração
  e trilha sonora para o personagem.
---

# Tatu Animação (Gemini CLI Workflow)

Skill dedicada à produção de vídeos animados, novas poses/expressões e narração do personagem **Tatu** — um tatu 2D ilustrado estilo *YouTube explainer* bem-humorado, usando `gemini-api` (`gemini-omni-1.2-flash`, `gemini-nano-banana-3`, `gemini-3.8-flash-tts` e `lyria-4`) com consistência visual garantida pelos 16 assets oficiais em [`./resources/`](./resources/).

> **Referências detalhadas (carregue sob demanda):**
> - Identidade visual, âncora de prompt e catálogo de assets: [`references/character-bible.md`](./references/character-bible.md)
> - Templates prontos de comandos e prompts: [`references/prompt-templates.md`](./references/prompt-templates.md)
> - Script auxiliar PowerShell (com suporte a `-DryRun`): [`scripts/tatu-gen.ps1`](./scripts/tatu-gen.ps1)

---

## 1. Pré-requisitos e Validação de Ambiente

Antes de gerar qualquer mídia, verifique se o `gemini-api` está instalado e autenticado:

```powershell
gemini-api whoami
```

- **Se `gemini-api` não estiver instalado:** informe o usuário e ofereça o caminho de instalação oficial da skill `gemini-api-cli` ou use como fallback os scripts Python do SDK da skill `gemini-omni-flash-api` (`google-genai >= 2.30.1` com `GEMINI_API_KEY`).
- **Dica de economia:** sempre valide primeiro com `--dry-run` (ou `-DryRun` no script auxiliar) antes de disparar gerações longas ou em `1080p`/`4k`.

---

## 2. Fluxo de Trabalho Padrão

### Passo 1 — Definir o formato e o roteiro curto
Alinhe rapidamente com o usuário (ou extraia do pedido):
1. **Formato:** `16:9` (YouTube horizontal) ou `9:16` (Reels / Shorts / TikTok).
2. **Duração:** `3s` a `15s` por clipe (`10s` padrão). Para cenas mais longas (até `30s`), planeje extensão por turnos com `--previous-interaction-id`.
3. **Resolução:** `720p` para prototipagem rápida; `1080p` para entrega final.
4. **Emoção principal:** `explicando`, `curioso`, `cetico`, `desconfiado`, `chocado` (ou gere uma nova expressão antes via `gemini-nano-banana-3`).

### Passo 2 — Selecionar as referências (Imagens + Vídeo-Base 3s)
Combine **1 a 2 referências de imagem** + o **vídeo-referência de 3s** (`resources/reference-video/tatu_motion_ref_3s.mp4`) para replicar exatamente o traço, o movimento 2D a 24fps, a paleta sépia/vintage e o enquadramento de palco do vídeo-base oficial:
- **Padrão oficial do canal (Apresentador na colina à direita + palco didático à esquerda):**
  - `full-personagem/semi frente.png` + `expressoes-sideview/tatu_<emocao> 02.png` + `reference-video/tatu_motion_ref_3s.mp4`
- **Plano frontal / reação direta pra câmera:** `full-personagem/frente.png` + `expressoes-variation/tatu_<emocao>.png`
- **Caminhando / perfil / virando:** `full-personagem/lado.png` + `full-personagem/semi costas.png` (e `costas.png` se virar completamente)

> [!IMPORTANT]
> **Regra do `gemini-omni-1.2-flash` para vídeo-referência:**
> - Passe `tatu_motion_ref_3s.mp4` **somente em novas gerações** (não é suportado em edição nem em extensão via `--previous-interaction-id`).
> - Para clipes de `11s`–`15s`, use no máximo **1** vídeo-referência; para `3s`–`10s`, até 3.

> [!WARNING]
> **Bug conhecido nos assets originais:** `resources/expressoes-sideview/tatu_exausto 02.png` é uma cópia idêntica de `tatu_explicando 02.png` (expressão animada/sorridente). **Nunca** use esse arquivo para cenas de cansaço — gere primeiro uma referência `exausto` com `gemini-nano-banana-3` (veja `references/prompt-templates.md`).

### Passo 3 — Escrever o prompt respeitando a fórmula do Vídeo-Base
1. Inclua o bloco **Character & Stage Anchor** de `references/character-bible.md` (Tatu no terço direito na colina + palco didático nos 2/3 esquerdos + colinas sépia/casinhas/postes + 2D 24fps).
2. **Vincule imagens e vídeo em linguagem natural** pela ordem em `-i` (ex.: *"Use the first image for the armadillo's full-body design, the second image for his facial expression, and the reference video for the exact 2D animation motion, warm storybook palette, hilltop framing, and Brazilian Portuguese narrator delivery"*). **Nunca** use tags depreciadas (`<IMAGE_REF_N>`, `<VIDEO_REF_N>`, `<FIRST_FRAME>`).
3. Estruture clipes de 10s no formato **Contraste `[0-5s]` → Virada Visual `[5-10s]`** com câmera estática (`"Fixed static camera, single unbroken shot, no scene cuts"`).
4. Defina o áudio no prompt:
   - **Padrão oficial (com lip-sync em PT-BR):** voz masculina brasileira calorosa e didática + fala curta entre aspas sincronizada com a virada visual + trilha leve de descoberta + SFX sutis.
   - **Sem fala (para dublar depois com `gemini-api tts`):** adicione explicitamente `"No dialogue. Only gentle storybook background music and soft visual transition sound effects."`

### Passo 4 — Executar a geração
Use diretamente `gemini-api` ou o helper [`scripts/tatu-gen.ps1`](./scripts/tatu-gen.ps1) (que já anexa `tatu_motion_ref_3s.mp4` por padrão no modo `video`!):

```powershell
# Exemplo rápido no padrão oficial do vídeo-base (valide com -DryRun primeiro!)
& "$HOME\.gemini\config\skills\tatu-animacao\scripts\tatu-gen.ps1" `
  -Mode video `
  -Angle semi-frente `
  -Expression explicando `
  -VideoRef motion-3s `
  -AspectRatio 16:9 `
  -Resolution 720p `
  -Prompt "[0-5s] Night sepia sky on the left shows a glowing moon pulling ocean waves gently; the armadillo points with his right hand while speaking in Brazilian Portuguese: 'Muita gente acha que a maré é só vento...' [5-10s] The sky smoothly transitions to a warm vintage teal showing gravity lines connecting moon and sea; he opens both arms enthusiastically saying: '...mas é a gravidade da Lua puxando o oceano inteiro!' Warm friendly Brazilian male narrator voice, gentle curious music and subtle sparkle SFX on the transition." `
  -Out ".\tatu_mares.mp4" `
  -DryRun
```

Para comandos manuais completos (`video`, `--async`/`--resume`, extensão `--previous-interaction-id`, `image`, `tts` e `music`), consulte [`references/prompt-templates.md`](./references/prompt-templates.md).

### Passo 5 — Validação e Entrega
Após a geração:
1. Confirme que o arquivo foi criado e tem tamanho > 0 bytes.
2. Se for vídeo com áudio separado (`tts` + `music`), use `ffmpeg` para mixar narração e trilha de fundo (-18 dB na trilha) se o usuário desejar o vídeo final pronto.
3. Guarde o `response_id` (via `-o json`) sempre que houver chance de o usuário pedir edição ou extensão (`--previous-interaction-id`).
