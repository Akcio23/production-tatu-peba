# Especificação Técnica — Visual, Efeitos, Som, Voz e Legendas (Tatu Shorts 9:16)

Este documento reúne todos os parâmetros exatos usados na produção validada do vídeo do Tatu em `9:16` para replicação fiel.

---

## 1. Direção de Arte e Composição Vertical (`9:16`)

- **Resolução e FPS:** `720x1280` (`9:16`), `24 fps`, H.264 (`libx264`, `-crf 18`, `-pix_fmt yuv420p`, `+faststart`).
- **Estilo:** Ilustração editorial 2D feita à mão com contornos pretos firmes (*ink lineart*), textura granulada vintage de livro ilustrado e sombreamento *cel shading* quente. **Nunca 3D CGI.**
- **Divisão do Quadro (Palco Vertical):**
  - **Metade inferior (~50%):** Tatu em destaque sobre a colina verde-oliva/ocre, maior na tela para valorizar expressões faciais e movimento da boca.
  - **Metade superior (~50%):** Céu amplo funcionando como **palco didático vivo** onde entram diagramas, raios-X, ícones caindo, flocos de neve, gráficos ou setas de engajamento.
  - **Câmera:** Estática (`"Vertical 9:16 framing, fixed static camera, single unbroken shot, no scene cuts"`).

### Bloco Base do Personagem (Character Anchor)
```text
2D hand-drawn cartoon explainer animation at 24fps with crisp black ink outlines, subtle grainy vintage storybook texture, and warm cel shading — strictly 2D editorial illustration style, never 3D CGI. Vertical 9:16 framing, fixed static camera, single unbroken shot, no scene cuts. Character: the golden-ochre armadillo narrator (round black-rimmed glasses, pointed peach-lined ears, striped snout, banded shell, red knotted neckerchief, beige t-shirt, patched brown overalls, three cream claws per hand/foot).
```

### Mapa de Assets Oficiais (`tatu-animacao/resources/`)
| Uso na cena | `angle` (`full-personagem/`) | `expression` | `expression_set` |
|---|---|---|---|
| Abertura dramática / susto | `semi frente.png` | `tatu_chocado 02.png` | `sideview` |
| Explicação empolgada | `semi frente.png` | `tatu_explicando 02.png` | `sideview` |
| Dúvida / vilões / alerta | `semi frente.png` | `tatu_desconfiado 02.png` | `sideview` |
| Ironia / observação | `semi frente.png` | `tatu_cetico 02.png` | `sideview` |
| Curiosidade | `semi frente.png` | `tatu_curioso 02.png` | `sideview` |
| Encerramento / CTA direto pra câmera | `frente.png` | `tatu_explicando.png` | `variation` |

> **Atenção:** Nunca use `expressoes-sideview/tatu_exausto 02.png` (é cópia duplicada de `tatu_explicando 02.png`).

---

## 2. Efeitos Visuais & Ritmo de Cena

Use marcações de tempo `[0-Xs]` e `[X-Ys]` dentro de cada prompt para criar a virada visual:
- **Transição de céu (Contraste → Revelação):** Ex.: céu noturno sépia estrelado nos primeiros segundos abrindo para azul-turquesa vintage na explicação.
- **Elementos gráficos no palco superior:**
  - Zoom circular com efeito pulsando (ex.: nó vermelho piscando);
  - Raio-X ilustrado com setas azuis que viram raio amarelo ziguezagueando;
  - Trio de ícones caindo em sequência (`[0-4s]`, `[4-7s]`, `[7-11s]`);
  - Clima temático (flocos de neve + tubo de vaso sanguíneo estreitando);
  - Balão discreto de alerta aparecendo no canto superior;
  - Fundo *sunburst* colorido (ocre, turquesa, coral, creme) com ícones de like e comentário no fechamento.

---

## 3. Voz e Dublagem (`gemini-3.8-flash-tts`)

- **API / Versão:** `genai.Client(http_options={"api_version": "v1beta"})`
- **Modelo:** `gemini-3.8-flash-tts`
- **Voz:** `Puck` (masculina, animada, expressiva, ótima cadência em PT-BR)
- **Direção de atuação (`speech_metadata`):**
  - Abertura: `"energetic, animated, expressive Brazilian Portuguese cartoon narrator, slightly dramatic and funny, enthusiastic storyteller pace"`
  - Explicação: `"lively, curious, animated Brazilian Portuguese explainer voice, clear didactic rhythm, playful emphasis"`
  - Alerta / Solução: `"warm, reassuring yet lively Brazilian Portuguese cartoon narrator, helpful and upbeat instructional tone"`
  - CTA Final: `"super cheerful, upbeat, playful Brazilian Portuguese YouTube host sign-off, smiling energetic voice"`
- **Formato retornado:** WAV 24 kHz mono PCM (convertido no FFmpeg para 48 kHz estéreo com ganho `volume=1.15`).

---

## 4. Trilha Sonora e Mixagem (`lyria-4` + `FFmpeg`)

- **Modelo:** `lyria-4` (`v1beta`, `timeout=300_000` ms)
- **Prompt padrão da trilha:**
  ```text
  Playful, cozy 65-second editorial YouTube explainer background music, warm acoustic guitar plucks, light marimba, subtle upright bass, soft brushed percussion, friendly curious lighthearted mood, 110 BPM, instrumental only, no vocals.
  ```
- **Mixagem recomendada no FFmpeg:**
  - Narração TTS: `volume=1.15` (em primeiro plano, limpa e inteligível)
  - Trilha Lyria 4: `volume=-18dB`, `afade=t=in:st=0:d=0.6`, `afade=t=out:st=(duracao-1.5):d=1.5`
  - Combinação: `amix=inputs=2:duration=first:dropout_transition=2:normalize=0`
  - Pausas entre cenas: `0.30s` de respiração natural; `0.18s` na cena final para corte seco.

---

## 5. Legendas para YouTube Shorts (`gemini-transcribe-1` + ASS)

- **Extração de timestamps:** `gemini-transcribe-1` (`v1beta`) com `mode: {"type": "verbatim", "timestamp_granularities": ["word"]}`.
- **Campos reais da anotação `word_info`:** `start_offset` (ex.: `"0.240s"`), `end_offset` (ex.: `"0.520s"`) e `text`.
- **Estilo visual `.ass` (`PlayResX: 720`, `PlayResY: 1280`):**
  - **Fonte:** `Impact`, tamanho `62`, caixa alta (`UPPERCASE`)
  - **Cores:** Branco (`&H00FFFFFF`) com contorno preto grosso (`Outline=5`, `Shadow=3`)
  - **Palavra ativa:** Amarelo vibrante (`{\c&H0033E0FF&\fscx108\fscy108}`) retornando ao branco/100% nas demais palavras do bloco
  - **Agrupamento:** Máximo `3` palavras ou `17` caracteres por bloco, quebrando naturalmente em pontuações (`.`, `!`, `?`, `,`, `:`)
  - **Zona segura Shorts:** `Alignment=2` (centralizado na base), `MarginV=245` (~19% acima da borda inferior, livre dos botões/título do YouTube Shorts e abaixo do rosto do Tatu).

---

## 6. Armadilhas Conhecidas (Já Resolvidas no Script)

1. **Bloqueio `content_blocked` ao usar vídeo-referência + fala:** sempre remova o áudio do `tatu_motion_ref_3s.mp4` (`ffmpeg -c:v copy -an`) antes de passar em `--video-reference`.
2. **Palavras que disparam filtro:** evite termos como `"lip-sync"` no prompt do `gemini-omni-1.2-flash`; descreva a atuação naturalmente (`"talks continuously from start to finish, moving his mouth clearly for every word"`).
3. **Caminho do `.ass` no Windows no FFmpeg:** converta barras para `/` e escape os dois-pontos da unidade (`c\:/...`) dentro de `ass='...'`.
