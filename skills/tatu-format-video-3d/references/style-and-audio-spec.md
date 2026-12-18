# Especificação Técnica 3D — Visual, Efeitos, Som, Voz e Legendas (Tatu Shorts 3D 9:16)

Este documento reúne todos os parâmetros exatos para replicar a **animação 3D cinematográfica** com **alternância dinâmica entre o Tatu 3D e animações 3D temáticas em tela cheia** (padrão `default.mp4` + `video_3d.mp4`), mantendo **100% da voz, personalidade, trilha e legendas** da skill base `tatu-formart-video`.

---

## 1. Direção de Arte 3D e Composição Vertical (`9:16`)

- **Resolução e FPS:** `720x1280` (`9:16`, suporta também `1080p`), `24 fps`, H.264 (`libx264`, `-crf 18`, `-pix_fmt yuv420p`, `+faststart`).
- **Estilo 3D (Referência `video_3d.mp4`):** Animação 3D estilizada nível longa-metragem (**Pixar / Illumination CGI**), com *subsurface scattering* suave na pele, tecidos táteis foscos, iluminação global quente natural (*golden hour* / *rim light* suave contornando orelhas e casco) e profundidade de campo cinematográfica (*shallow depth of field* / *bokeh* suave no fundo). **Nunca 2D plano, nunca fotorrealismo assustador.**
- **Cenário Padrão 3D:** Colina verdejante exuberante com fios de grama 3D detalhados e pequenas margaridas brancas no solo, colinas desfocadas ao fundo e céu amplo com nuvens volumétricas suaves.
- **Divisão do Quadro (Dois Modos de Cena Alternados — Padrão `default.mp4`):**
  1. **Cena `type: "tatu"` (Host 3D na colina):**
     - **Terço inferior e centro (~60%):** Tatu 3D de corpo inteiro sobre a grama, centralizado e bem iluminado, falando diretamente para a câmera com atuação expressiva de rosto, olhos, sobrancelhas, boca e mãos.
     - **Terço superior (~40%):** Céu aberto com nuvens suaves ou **eco visual** da animação anterior (ex.: raios azuis e bolhas translúcidas suavemente no céu atrás do Tatu logo após um corte de volta do B-roll, garantindo continuidade cinematográfica igual aos `00:08–00:09` de `default.mp4`).
     - **Câmera:** Estática ou com respiração imperceptível (`"Vertical 9:16 framing, fixed static camera, single unbroken shot, no scene cuts"`).
  2. **Cena `type: "broll"` (Animação 3D Temática em Tela Cheia — Voice-Over):**
     - **Quadro inteiro 9:16 (100% do palco):** Sem o Tatu em tela! Dedicado exclusivamente à visualização didática 3D do fenômeno/tema (ex.: sol brilhante no topo, moléculas de ar translúcidas flutuando por toda a tela, feixes volumétricos, ondas luminosas colidindo e explodindo em raios radiais).
     - **Zona segura inferior (~25%):** Mantém a base visualmente mais limpa para as legendas Shorts (`MarginV=245`) terem leitura perfeita.
     - **Câmera:** Movimento suave cinematográfico acompanhando a ação 3D (`smooth cinematic camera motion`), mantendo exatamente o mesmo estilo **Pixar / Illumination 3D CGI** (`24 fps`) para que o corte entre `tatu` e `broll` pareça do mesmo filme!

### Bloco Base das Animações Temáticas (`BROLL_STYLE_ANCHOR_3D`)
```text
Pixar and Illumination-style 3D CGI educational cutaway animation at 24fps, matching a high-end stylized animated feature film aesthetic with tactile volumetric shaders, glowing translucent materials, luminous particles, rich volumetric lighting, and cinematic shallow depth of field — strictly stylized 3D CGI animation, never 2D flat cartoon, never photorealistic stock footage. Vertical 9:16 full-screen composition, smooth cinematic camera motion, clean visual storytelling with no on-screen text, no subtitles, and no armadillo character in the frame — pure thematic 3D visual explanation.
```

### Estrutura de Alternância Recomendada (Ritmo de Retenção Shorts)
| Posição | `type` | Duração típica | Papel narrativo | Continuidade visual |
|---|---|---|---|---|
| **Abertura (Hook)** | `tatu` | `3s–5s` | Pergunta curiosa / gancho emocional (`curioso` ou `chocado`) | Tatu 3D na colina verde sob céu claro |
| **Explicação Parte 1** | `broll` | `5s–9s` | Visualização 3D em tela cheia do conceito base (em *voice-over*) | Corte seco para o fenômeno 3D no mesmo estilo Pixar |
| **Clímax / Mecanismo** | `broll` (ou `tatu`) | `5s–8s` | Ação principal / colisão / reação física em 3D | Continua o palco 3D do `broll` anterior ou intercala reação rápida do Tatu |
| **Punchline / "Aha!"** | `tatu` | `3s–6s` | Tatu volta confirmando a resposta (`explicando` ou `chocado`) | **Eco visual no céu atrás do Tatu** (mesmas cores/partículas do `broll` anterior!) |
| **Curiosidade Extra** | `broll` | `5s–8s` | Segundo exemplo visual 3D (ex.: pôr do sol, consequência, comparação) | Novo palco 3D em tela cheia acompanhando o *voice-over* |
| **Fechamento / CTA** | `tatu` | `4s–6s` | Despedida animada + chamada para curtir/comentar (`explicando`) | Tatu 3D na colina com ícones 3D sutis no céu |

### Bloco Base do Personagem 3D (Character Anchor 3D)
```text
Pixar and Illumination-style 3D CGI animated explainer video at 24fps with tactile materials, soft subsurface skin scattering, warm natural sunlight with subtle rim lighting, and cinematic shallow depth of field — strictly high-end stylized 3D CGI animation, never 2D flat cartoon. Vertical 9:16 framing, fixed static camera, single unbroken shot, no scene cuts. Character: the anthropomorphic golden-ochre 3D armadillo narrator standing full-body on a lush green grassy hilltop dotted with small white daisies (warm golden-ochre skin with subtle textured forearms, rosy snout, large pointed ears with peach inner ears, articulated banded brown-and-ochre armored shell and striped tail, thin round black-rimmed glasses, red knotted neckerchief around the neck, beige short-sleeve shirt, distressed dark brown canvas overalls with stitched chest pocket, brass buttons, and stitched square fabric patches on both knees, expressive clawed hands and feet).
```

### Detalhes do Personagem que NUNCA Podem Mudar
- **Óculos:** redondos de armação preta fina.
- **Lenço:** vermelho vivo amarrado com nó frontal no pescoço.
- **Camisa & Macacão:** camisa bege de manga curta + macacão marrom escuro rústico de lona com bolso frontal costurado, botões de latão e remendos costurados nos dois joelhos.
- **Casco e cauda:** placas listradas em tons de ocre dourado e marrom terroso com textura 3D orgânica.
- **Focinho e orelhas:** focinho rosado expressivo e orelhas grandes pontudas com interior pêssego.

### Mapa de Assets 3D Oficiais (`tatu-thumbnail-shorts/resources/` ou `resources/`)
| Uso na cena | `pose` | `ref_extra` sugerido | Descrição da pose 3D |
|---|---|---|---|
| Abertura dramática / susto / choque | `chocado` | `neutro` | Olhos arregalados, boca aberta, braços erguidos |
| Pergunta intrigante / ciência / mistério | `curioso` | `neutro` | Olhos curiosos, sobrancelhas erguidas, pose pensativa |
| Explicação empolgada / didática | `explicando` | `neutro` | Sorridente, dedo indicador levantado, falando animado |
| Ironia / mito vs. verdade | `cetico` | `neutro` | Braços cruzados, sobrancelha arqueada, sorriso irônico |
| Alerta / vilões / erro comum | `desconfiado` | `neutro` | Sobrancelhas franzidas, dedo apontando |
| Base canônica / fala natural / CTA | `neutro` | *(nenhum)* | Sorriso simpático relaxado, corpo inteiro frontal 3/4 |
| Olhando para objeto 3D à esquerda | `lado` | `neutro` | Perfil lateral esquerdo completo |
| Observando fenômeno/horizonte épico | `semi-costas` ou `costas` | `neutro` | Vista traseira 3/4 ou costas completas destacando o casco |

### Vídeo-Referência Silencioso 3D (`resources/tatu_3d_motion_ref_3s_silent.mp4`)
- Extraído dos primeiros `3.42s` do `video_3d.mp4` (`720x1280`, `24 fps`, sem trilha de áudio).
- Serve como âncora de movimento 3D, cadência de piscar de olhos, gesticulação com as mãos, shader da grama com margaridas e iluminação quente Pixar — **sem áudio** (evitando bloqueio `content_blocked`) e **sem os raios azuis do segundo 7–10** (evitando contaminação visual em outros temas).

---

## 2. Efeitos Visuais 3D & Ritmo de Cena

Use marcações de tempo `[0-Xs]` e `[X-Ys]` no `visual_prompt` descrevendo elementos **3D volumétricos e iluminação interativa** no céu superior:
- **Objetos 3D translúcidos/holográficos:** moléculas de vidro/bolha flutuando, esferas brilhantes, miniaturas 3D realistas (planetas, fibras musculares 3D, íons metálicos, flocos de neve 3D).
- **Luz volumétrica e partículas:** raios solares (*god rays*), ondas luminosas ondulando em 3D (vermelhas longas, azuis curtas), faíscas elétricas 3D, explosões de luz que alteram a cor do céu e refletem nos óculos e casco do Tatu.
- **Atuação física 3D:** gestos amplos — abrir os braços com as palmas para cima, apontar o dedo indicador para o céu, contar nos dedos, arregalar os olhos e sorrir largamente olhando para a câmera.

---

## 3. Voz e Dublagem (`gemini-3.8-flash-tts`) — Herdado de `tatu-formart-video`

- **API / Versão:** `genai.Client(http_options={"api_version": "v1beta"})`
- **Modelo:** `gemini-3.8-flash-tts`
- **Voz:** `Puck` (masculina, animada, expressiva, excelente cadência em PT-BR)
- **Direção de atuação (`speech_metadata`):**
  - Abertura: `"energetic, animated, expressive Brazilian Portuguese cartoon narrator, slightly dramatic and funny, enthusiastic storyteller pace"`
  - Explicação: `"lively, curious, animated Brazilian Portuguese explainer voice, clear didactic rhythm, playful emphasis"`
  - Alerta / Solução: `"warm, reassuring yet lively Brazilian Portuguese cartoon narrator, helpful and upbeat instructional tone"`
  - CTA Final: `"super cheerful, upbeat, playful Brazilian Portuguese YouTube host sign-off, smiling energetic voice"`
- **Formato:** WAV 24 kHz mono PCM (convertido no FFmpeg para 48 kHz estéreo com ganho `volume=1.15`).

---

## 4. Trilha Sonora e Mixagem (`lyria-4` + `FFmpeg`) — Herdado de `tatu-formart-video`

- **Modelo:** `lyria-4` (`v1beta`, `timeout=300_000` ms)
- **Prompt padrão da trilha:**
  ```text
  Playful, cinematic 65-second 3D animated explainer background music, warm acoustic guitar plucks, light marimba, gentle pizzicato strings, subtle upright bass, soft brushed percussion, friendly curious Pixar-like lighthearted mood, 110 BPM, instrumental only, no vocals.
  ```
- **Mixagem recomendada no FFmpeg:**
  - Narração TTS: `volume=1.15` (primeiro plano limpo e inteligível)
  - Trilha Lyria 4: `volume=-18dB`, `afade=t=in:st=0:d=0.6`, `afade=t=out:st=(duracao-1.5):d=1.5`
  - Combinação: `amix=inputs=2:duration=first:dropout_transition=2:normalize=0`
  - Pausas entre cenas: `0.30s` de respiração natural; `0.18s` na cena final para corte seco.

---

## 5. Legendas para YouTube Shorts (`gemini-transcribe-1` + ASS) — Herdado de `tatu-formart-video`

- **Extração de timestamps:** `gemini-transcribe-1` (`v1beta`) com `mode: {"type": "verbatim", "timestamp_granularities": ["word"]}`.
- **Estilo visual `.ass` (`PlayResX: 720`, `PlayResY: 1280`):**
  - **Fonte:** `Impact`, tamanho `62`, caixa alta (`UPPERCASE`)
  - **Cores:** Branco (`&H00FFFFFF`) com contorno preto grosso (`Outline=5`, `Shadow=3`)
  - **Palavra ativa:** Amarelo vibrante (`{\c&H0033E0FF&\fscx108\fscy108}`) retornando ao branco/100% nas demais palavras do bloco
  - **Agrupamento:** Máximo `3` palavras ou `17` caracteres por bloco, quebrando naturalmente em pontuações (`.`, `!`, `?`, `,`, `:`)
  - **Zona segura Shorts:** `Alignment=2` (centralizado na base), `MarginV=245` (~19% acima da borda inferior, livre da UI do Shorts e sem tampar o rosto do Tatu).

---

## 6. Armadilhas Conhecidas (Já Resolvidas no Script)

1. **Bloqueio `content_blocked` ao usar vídeo-referência + fala:** use sempre um vídeo-referência **sem áudio** (`tatu_3d_motion_ref_3s_silent.mp4`). Se passar um vídeo próprio com `--motion-ref`, o script remove o áudio automaticamente (`ffmpeg -an`).
2. **Palavras que disparam filtro:** nunca escreva `"lip-sync"` no prompt do `gemini-omni-1.2-flash`; descreva a atuação naturalmente (`"talks continuously from start to finish without pausing, moving his mouth clearly for every word"`).
3. **Contaminação de estilo 2D:** nunca misture assets 2D da pasta `tatu-animacao` com o pipeline 3D; use exclusivamente os 9 renders 3D (`chocado.png`, `curioso.png`, `explicando.png`, `neutro.png`, etc.) e o vídeo-referência 3D silencioso.
4. **Caminho do `.ass` no Windows no FFmpeg:** converta barras para `/` e escape os dois-pontos da unidade (`c\:/...`) dentro de `ass='...'`.
5. **Contaminação do Tatu em cenas `broll`:** **nunca** passe `tatu_3d_motion_ref_3s_silent.mp4` nem os renders PNG do Tatu em cenas `"type": "broll"` — senão o Omni Flash força o Tatu ou a colina a reaparecer no quadro. O script `build_tatu_short_3d.py` já omite esses anexos automaticamente em cenas `broll` e também pula o `silencedetect` de abertura de boca no FFmpeg, ajustando o ritmo do B-roll diretamente à duração do *voice-over*.
