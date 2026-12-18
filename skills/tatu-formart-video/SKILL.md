---
name: tatu-formart-video
description: >-
  Workflow simplificado de produção de YouTube Shorts / Reels (9:16) do personagem Tatu
  com lip-sync contínuo, dublagem animada em Gemini TTS (voz Puck), trilha instrumental
  Lyria 4 e legendas estilo Shorts palavra por palavra (gemini-transcribe-1 + FFmpeg/ASS).
  Use esta skill sempre que o usuário pedir para replicar o formato de vídeo vertical do
  Tatu, criar novos Shorts explicativos do Tatu ou automatizar um roteiro em vídeo pronto.
---

# Tatu Format Video — Pipeline Simplificado para YouTube Shorts (9:16)

Esta skill empacota **todo o formato validado** de vídeo vertical (`9:16`, `720x1280`, `24 fps`) do personagem **Tatu** — desde o roteiro até o MP4 final com:
1. **Dublagem animada em PT-BR** (`gemini-3.8-flash-tts`, voz `Puck` + `speech_metadata` expressivo)
2. **Legendas estilo YouTube Shorts** com destaque amarelo palavra por palavra (`gemini-transcribe-1` + `.ass` queimado via `FFmpeg`)
3. **Animação 2D consistente com boca acompanhando 100% da fala** (`gemini-omni-1.2-flash` + assets oficiais da skill `tatu-animacao` + vídeo-referência silencioso)
4. **Trilha sonora editorial leve** (`lyria-4`, mixada a `-18 dB` com *fade-in* e *fade-out*)

> **Arquivos desta skill:**
> - Especificação completa de visual, som, voz, efeitos e armadilhas evitadas: [`references/style-and-audio-spec.md`](./references/style-and-audio-spec.md)
> - Script automatizado ponta a ponta (1 comando): [`scripts/build_tatu_short.py`](./scripts/build_tatu_short.py)
> - Modelo pronto de roteiro JSON: [`examples/roteiro_exemplo.json`](./examples/roteiro_exemplo.json)

---

## 1. Pré-requisitos

- **Python >= 3.10** com `google-genai >= 3.8.0` (`pip install -U google-genai`)
- **`GEMINI_API_KEY`** configurada nas variáveis de ambiente
- **`ffmpeg` e `ffprobe`** no `PATH` (com suporte a `libass` e `libx264`)
- **Assets oficiais do Tatu** na pasta padrão da skill `tatu-animacao`:
  `C:\Users\Pedro PC\.gemini\config\skills\tatu-animacao\resources\` (ou passe `--assets-dir`)
- **Script oficial de geração Omni Flash:**
  `C:\Users\Pedro PC\.gemini\config\plugins\gemini-api\skills\gemini-omni-flash-api\scripts\video\generate_video.py`

---

## 2. Como Replicar um Vídeo Novo em 2 Passos (Forma Mais Simples)

### Passo 1 — Monte um arquivo `roteiro.json`
Copie [`examples/roteiro_exemplo.json`](./examples/roteiro_exemplo.json) e edite apenas as cenas (`narration`, `visual_prompt`, `expression`, `angle` e `tts_style`).

Regras de ouro do roteiro:
- **5 a 7 cenas curtas** (entre `4s` e `11s` por cena; total de `40s` a `58s` para Shorts).
- **Cena 1 (Gancho):** Tatu com reação forte (`chocado`) + elemento visual chamativo no céu superior relacionado ao tema.
- **Cenas do Meio (Explicação):** `angle: "semi-frente"` na metade inferior da tela + diagramas/ícones animados na **metade superior** do céu.
- **Cena Final (CTA):** `angle: "frente"`, `expression: "explicando"`, `expression_set: "variation"`, fundo colorido *sunburst* com ícones de like/comentário e corte seco (`pad: 0.18`).

### Passo 2 — Rode o pipeline completo com 1 comando

```powershell
python ".\skill\tatu-formart-video\scripts\build_tatu_short.py" `
  --roteiro ".\skill\tatu-formart-video\examples\roteiro_exemplo.json" `
  --work-dir ".\meu_novo_short" `
  --out ".\meu_novo_short_9x16.mp4"
```

Para pular etapas já geradas (ex.: só ajustar legendas ou mixagem de áudio sem regerar vídeos), use `--skip-audio` e/ou `--skip-video`.

---

## 3. Os 5 Pilares do Formato (O Que Faz Funcionar Sempre)

1. **Dublagem ANTES da animação:**
   O script gera primeiro os WAVs no `gemini-3.8-flash-tts`, mede a duração exata de cada fala e calcula a duração inteira (`ceil(tts) + 1`, entre `3s` e `15s`) de cada clipe de vídeo. Isso impede que o vídeo corte a fala do Tatu no meio.
2. **Vídeo-referência silencioso para lip-sync sem bloqueio:**
   O `tatu_motion_ref_3s.mp4` original contém áudio falado. Se você passar um vídeo-referência com voz + pedir fala no prompt do `gemini-omni-1.2-flash`, o filtro de segurança bloqueia (`content_blocked` por proteção contra clonagem de voz). O script cria automaticamente uma cópia sem áudio (`ffmpeg -c:v copy -an`) e passa a fala exata em PT-BR no prompt — mantendo **100% do traço 2D a 24fps** e fazendo a boca do Tatu mexer continuamente do início ao fim!
3. **Nunca escreva `"lip-sync"` no prompt do vídeo:**
   Use linguagem natural de atuação: `"Throughout the entire Xs, the armadillo talks continuously from start to finish without pausing, moving his mouth clearly for every word in energetic Brazilian Portuguese: '...'"`.
4. **Sincronização fina de boca + voz consistente (`setpts` + Gemini TTS):**
   O script detecta a janela de fala nativa de cada clipe gerado (`silencedetect`), alinha o início da abertura da boca com a primeira palavra do TTS e ajusta suavemente o `setpts` (`0.80x` a `1.25x`), substituindo o áudio pelo **Gemini 3.8 Flash TTS** (`Puck`). Resultado: boca mexendo o tempo inteiro + mesma voz em todas as cenas.
5. **Legendas estilo YouTube Shorts com timestamps reais (`gemini-transcribe-1`):**
   Cada WAV do TTS é transcrito com `timestamp_granularities: ["word"]` (`start_offset` / `end_offset`). O script agrupa em blocos curtos de **2 a 3 palavras** em caixa alta, fonte **`Impact`**, contorno preto grosso (`Outline=5`), destaque amarelo vibrante (`#FFE033`) + leve pop (`108%`) na palavra ativa, posicionadas na **zona segura do Shorts** (`MarginV=245` em `720x1280`).

---

## 4. Validação Rápida Pós-Render

Sempre confira após gerar o MP4 final:
1. `ffprobe` confirmando `720x1280`, `24 fps`, `h264` + `aac` `48000 Hz` estéreo.
2. Folha de contato automática (`contact_sheet_9x16.png` gerada pelo script no `--work-dir`) para inspecionar visualmente enquadramento, consistência do Tatu e posicionamento das legendas nas 6 cenas.
