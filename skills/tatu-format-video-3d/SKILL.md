---
name: tatu-format-video-3d
description: >-
  Workflow de produção de YouTube Shorts / Reels (9:16) do personagem Tatu em animação 3D
  cinematográfica (estilo Pixar/Illumination, baseado em default.mp4 e video_3d.mp4), com
  alternância dinâmica entre o Tatu 3D na colina e animações 3D temáticas em tela cheia (B-roll),
  mantendo a mesma voz Puck (gemini-3.8-flash-tts), identidade do personagem, trilha Lyria 4 e
  legendas palavra por palavra (gemini-transcribe-1 + FFmpeg/ASS) da skill tatu-formart-video.
  Use esta skill sempre que o usuário pedir vídeos verticais, Shorts, Reels ou animações
  3D explicativas do personagem Tatu.
---

# Tatu Format Video 3D — Pipeline para YouTube Shorts 3D (9:16)

Esta skill replica o formato **3D cinematográfico com alternância Tatu + Animações Temáticas 3D** (`9:16`, `720x1280`, `24 fps`, baseado em `default.mp4` e `video_3d.mp4`) mantendo **100% da voz, personalidade, trilha e legendas** validados na skill `tatu-formart-video`:
1. **Dublagem animada em PT-BR** (`gemini-3.8-flash-tts`, voz `Puck` + `speech_metadata` expressivo)
2. **Alternância 3D Pixar/Illumination consistente** (`gemini-omni-1.2-flash`):
   - **Cenas `"type": "tatu"`:** Tatu 3D na colina verde falando para a câmera (renders 3D oficiais + vídeo-referência 3D silencioso + alinhamento de boca no FFmpeg)
   - **Cenas `"type": "broll"`:** Animações 3D temáticas **em tela cheia (sem o Tatu)** ilustrando o assunto em *voice-over* (text-to-video 3D Pixar ou com `ref_images` temáticas opcionais)
3. **Legendas estilo YouTube Shorts** com destaque amarelo palavra por palavra (`gemini-transcribe-1` + `.ass` queimado via `FFmpeg`)
4. **Trilha sonora editorial cinematográfica leve** (`lyria-4`, mixada a `-18 dB` com *fade-in* e *fade-out*)

> **Arquivos desta skill:**
> - Especificação 3D completa (visual, shaders, VFX, voz, trilha, legendas e armadilhas): [`references/style-and-audio-spec.md`](./references/style-and-audio-spec.md)
> - Script automatizado ponta a ponta (1 comando + `--dry-run`): [`scripts/build_tatu_short_3d.py`](./scripts/build_tatu_short_3d.py)
> - Roteiro JSON 3D pronto (baseado em *"Por que o céu é azul?"*): [`examples/roteiro_exemplo_3d.json`](./examples/roteiro_exemplo_3d.json)
> - Vídeo-referência 3D silencioso (`3.42s`, `24fps`, sem áudio): [`resources/tatu_3d_motion_ref_3s_silent.mp4`](./resources/tatu_3d_motion_ref_3s_silent.mp4)

---

## 1. Pré-requisitos

- **Python >= 3.10** com `google-genai >= 3.8.0` (`pip install -U google-genai`)
- **`GEMINI_API_KEY`** configurada (ou `gemini-api` CLI autenticada via `gemini-api whoami`)
- **`ffmpeg` e `ffprobe`** no `PATH` (com `libass` e `libx264`)
- **Renders 3D oficiais do Tatu:** localizados automaticamente na skill irmã `../tatu-thumbnail-shorts/resources/` (`chocado.png`, `curioso.png`, `explicando.png`, `cetico.png`, `desconfiado.png`, `neutro.png`, `lado.png`, `semi-costas.png`, `costas.png`) ou via `--assets-dir`
- **Script oficial Omni Flash:** `C:\Users\Pedro PC\.gemini\config\plugins\gemini-api\skills\gemini-omni-flash-api\scripts\video\generate_video.py`

---

## 2. Como Produzir um Short 3D Novo (Fluxo Principal)

### Passo 1 — Monte um `roteiro_3d.json`
Copie [`examples/roteiro_exemplo_3d.json`](./examples/roteiro_exemplo_3d.json) e edite cada cena (`type`, `pose`, `ref_extra`, `narration`, `tts_style`, `visual_prompt`).

Regras de ouro do roteiro 3D com alternância:
- **5 a 6 cenas curtas** (`3s` a `10s` por cena; total entre `35s` e `58s`), **alternando** entre `"type": "tatu"` e `"type": "broll"` (aliases aceitos: `"animacao"`, `"tema"`, `"cutaway"`):
  - **Padrão ouro (`default.mp4`):** `tatu` (hook) → `broll` (explicação 3D em tela cheia) → `broll` ou `tatu` (clímax visual) → `tatu` (punchline com **eco visual** do tema no céu atrás dele!) → `broll` (curiosidade extra) → `tatu` (CTA).
- **Cenas `"type": "tatu"` (padrão se `type` for omitido):**
  - **Poses 3D válidas (`pose` / `ref_extra`):** `chocado`, `curioso`, `explicando`, `cetico`, `desconfiado`, `neutro`, `lado`, `semi-costas`, `costas`. Mantenha `"ref_extra": "neutro"` para travar proporções 3D, óculos redondos, lenço vermelho e macacão marrom remendado.
  - Quando o Tatu voltar logo após um `broll`, descreva um **eco visual sutil** no céu atrás da colina (mesmas cores/raios/partículas do `broll` anterior) para continuidade cinematográfica.
- **Cenas `"type": "broll"` (animação 3D temática em tela cheia):**
  - Não precisa de `pose` nem `ref_extra` (o script omite automaticamente os renders e o motion-ref do Tatu para evitar contaminação visual!).
  - Opcionalmente aceita `"ref_images": ["caminho/img.png"]` e/ou `"video_reference": "caminho/ref.mp4"` específicos do tema.
  - Descreva a visualização 3D no estilo **Pixar/Illumination** ocupando o quadro 9:16 inteiro, mantendo os 25% inferiores menos poluídos para as legendas Shorts.
- **Nunca escreva `"lip-sync"` nem peça estilo 2D** no `visual_prompt`.

### Passo 2 — Valide sem gastar créditos (`--dry-run`)
```powershell
python ".\explainer-video\skills\tatu-format-video-3d\scripts\build_tatu_short_3d.py" `
  --roteiro ".\explainer-video\skills\tatu-format-video-3d\examples\roteiro_exemplo_3d.json" `
  --work-dir ".\meu_short_3d" `
  --out ".\meu_short_3d_9x16.mp4" `
  --dry-run
```

### Passo 3 — Gere o Short 3D completo com 1 comando
```powershell
python ".\explainer-video\skills\tatu-format-video-3d\scripts\build_tatu_short_3d.py" `
  --roteiro ".\explainer-video\skills\tatu-format-video-3d\examples\roteiro_exemplo_3d.json" `
  --work-dir ".\meu_short_3d" `
  --out ".\meu_short_3d_9x16.mp4"
```

Use `--skip-audio` e/ou `--skip-video` para ajustar legendas ou mixagem sem regerar etapas prontas.

---

## 3. Atalho Rápido via `gemini-api` CLI (Cena 3D Avulsa ou Teste)

Se quiser gerar rapidamente **uma única cena 3D** ou testar dublagem/trilha pelo terminal usando a skill `gemini-api-cli`:

```powershell
# 1) Testar voz Puck em PT-BR
gemini-api tts "Por que o céu é azul? A luz branca do sol mistura todas as cores!" `
  -m gemini-3.8-flash-tts -v Puck --out .\teste_voz.wav

# 2) Gerar 1 clipe 3D do Tatu (9:16) com pose 3D + vídeo-referência silencioso
gemini-api video "Use the first image for the 3D armadillo character and the reference video for the Pixar-style 3D CGI rendering, warm sunlight, and green daisy hilltop. Vertical 9:16 fixed static camera. Throughout the entire 5 seconds, the 3D armadillo talks continuously moving his mouth clearly for every word in energetic Brazilian Portuguese asking why the sky is blue." `
  -m gemini-omni-1.2-flash `
  -i ".\explainer-video\skills\tatu-thumbnail-shorts\resources\curioso.png" `
  -i ".\explainer-video\skills\tatu-thumbnail-shorts\resources\neutro.png" `
  -i ".\explainer-video\skills\tatu-format-video-3d\resources\tatu_3d_motion_ref_3s_silent.mp4" `
  --aspect-ratio 9:16 --resolution 720p --out .\cena_tatu_3d_teste.mp4

# 3) Gerar 1 clipe B-roll 3D temático em tela cheia (9:16, sem o Tatu)
gemini-api video "Pixar and Illumination-style 3D CGI educational cutaway animation at 24fps, vertical 9:16 full-screen composition, no character on screen, no on-screen text. Glowing golden 3D sun at top center shining a volumetric white light beam down through floating translucent glass-like 3D air molecule bubbles; short electric-blue zigzag waves collide with the bubbles and burst into radiant blue light rays across the sky." `
  -m gemini-omni-1.2-flash `
  --aspect-ratio 9:16 --resolution 720p --out .\cena_broll_3d_teste.mp4
```

---

## 4. Validação Obrigatória Pós-Render

Antes de entregar o MP4 final ao usuário, verifique sempre:
1. **`ffprobe`:** confirmar `720x1280` (ou `1080x1920`), `24 fps`, `h264` + `aac` `48000 Hz` estéreo.
2. **Folha de contato (`contact_sheet_3d_9x16.png` no `--work-dir`):** inspecionar visualmente se:
   - Há **alternância clara** entre cenas do Tatu 3D na colina e cenas `broll` temáticas 3D em tela cheia;
   - O Tatu permaneceu **100% em 3D Pixar** (óculos redondos pretos, lenço vermelho, macacão marrom remendado, casco listrado), sem voltar para 2D;
   - As cenas `broll` mantiveram a **mesma estética 3D Pixar/Illumination**, sem texto alucinado na tela e sem o Tatu invadindo o quadro;
   - As legendas estão limpas na zona segura inferior.
