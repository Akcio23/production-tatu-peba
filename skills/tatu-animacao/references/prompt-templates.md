# Templates de Prompts & Comandos (`gemini-api`)

> Assuma `$RES = "$HOME\.gemini\config\skills\tatu-animacao\resources"` no PowerShell.

---

## 1. Vídeo R2V Oficial — Padrão `tatu_base` (Imagens + Vídeo-Referência 3s + Lip-Sync PT-BR)

Este é o **template principal** da skill: combina `semi frente.png` + `tatu_explicando 02.png` + `tatu_motion_ref_3s.mp4` para replicar exatamente o estilo visual, o enquadramento na colina à direita, o palco didático animado à esquerda, a paleta sépia/vintage e o estilo de atuação do vídeo-base oficial.

```powershell
$RES = "$HOME\.gemini\config\skills\tatu-animacao\resources"

gemini-api video `
  -m gemini-omni-1.2-flash `
  -i "$RES\full-personagem\semi frente.png" `
  -i "$RES\expressoes-sideview\tatu_explicando 02.png" `
  -i "$RES\reference-video\tatu_motion_ref_3s.mp4" `
  --aspect-ratio 16:9 `
  --resolution 720p `
  --out ".\tatu_explicacao_oficial.mp4" `
  "Use the first image for the armadillo character's full-body design, the second image for his expressive face, and the reference video for the exact 2D animation motion style, 24fps timing, warm sepia-storybook palette, countryside hill background, and fixed camera composition. Fixed static wide shot, single unbroken scene, no scene cuts. The golden-ochre armadillo narrator stands on the grassy hilltop in the right third of the frame facing 3/4 left, wearing round black glasses, red knotted neckerchief, beige t-shirt, and patched brown overalls. [0-5s] The dark sepia starry sky on the left shows [INSIRA CENÁRIO A DO TEMA]; the armadillo opens his clawed hands and then points with his right index finger toward the illustration on the left, speaking with clear lip-sync in Brazilian Portuguese: '[FALA PARTE 1]'. [5-10s] The sky smoothly transforms into a soft vintage blue-gray filled with [INSIRA CENÁRIO B / EXPLICAÇÃO VISUAL]; the armadillo opens both arms enthusiastically as glowing graphic effects animate behind him, speaking: '[FALA PARTE 2]', then relaxes into a subtle knowing smile. Audio: Warm, friendly Brazilian Portuguese male storyteller voice matching the reference video, gentle curious acoustic discovery music, and subtle magical whoosh/sparkle SFX on the sky transition."
```

> **Adaptação para Reels / Shorts (`9:16`):** troque `--aspect-ratio 16:9` por `--aspect-ratio 9:16` e ajuste a frase de composição para posicionar o Tatu na **metade inferior direita** sobre a colina, deixando a **metade superior** como palco didático animado.

---

## 1B. Vídeo R2V Somente com Imagens (sem vídeo-referência)

Use quando quiser um cenário totalmente diferente do vilarejo nas colinas (ex.: estúdio minimalista creme):

```powershell
$RES = "$HOME\.gemini\config\skills\tatu-animacao\resources"

gemini-api video `
  -m gemini-omni-1.2-flash `
  -i "$RES\full-personagem\semi frente.png" `
  -i "$RES\expressoes-sideview\tatu_explicando 02.png" `
  --aspect-ratio 9:16 `
  --resolution 1080p `
  --out ".\tatu_explicando.mp4" `
  "Use the first image as the full-body character reference and the second image for the expressive smiling face, NOT as literal starting frames. 2D hand-drawn cartoon animation with bold black outlines, subtle grainy texture, and warm cel shading — strictly 2D editorial explainer style, never 3D. The golden-ochre armadillo narrator wearing round black glasses, red knotted neckerchief, and patched brown overalls stands in a cozy minimalist cream studio background with subtle floating doodle diagrams. He gestures enthusiastically with his clawed hands, tilts his head, and adjusts his glasses while explaining a fascinating idea. Single unbroken continuous shot, no scene cuts. Audio: No dialogue, only gentle upbeat acoustic pluck background ambience and soft paper-sketch foley."
```

> **Dica:** Para gerar com fala em português direto no vídeo, substitua a parte `Audio:` por:
> `Audio: Cheerful, slightly witty Brazilian Portuguese male narrator voice saying: "Calma que eu te explico isso em dez segundos!" with crisp studio audio and subtle upbeat acoustic guitar underscore.`

---

## 2. Vídeo com Reação Rápida (Chocado → Cético com Timecodes)

```powershell
$RES = "$HOME\.gemini\config\skills\tatu-animacao\resources"

gemini-api video `
  -m gemini-omni-1.2-flash `
  -i "$RES\full-personagem\frente.png" `
  -i "$RES\expressoes-variation\tatu_chocado.png" `
  -i "$RES\expressoes-variation\tatu_cetico.png" `
  --aspect-ratio 16:9 `
  --resolution 720p `
  --out ".\tatu_reacao.mp4" `
  "Use the first image for full-body proportions, the second image for the shocked expression, and the third image for the skeptical expression. 2D hand-drawn cartoon animation with bold black ink outlines and subtle grainy texture against a clean warm off-white editorial backdrop. Single continuous unbroken medium shot, no scene cuts. [0-4s] The armadillo narrator looks straight at the camera with wide shocked eyes and lowered ears, mouth open in disbelief. [4-10s] He slowly blinks, raises his ears back up, narrows his eyes into the skeptical smirk from the third image, and crosses his arms slowly. No dialogue, subtle comedic cartoon percussion accents."
```

---

## 3. Fluxo Assíncrono + Extensão Multi-Turn (até 30s)

Capture o `response_id` com `-o json` para continuar a cena mantendo cenário, voz e traço 2D:

```powershell
# Turno 1 (gera e captura JSON)
$turn1 = gemini-api video `
  -m gemini-omni-1.2-flash `
  -i "$RES\full-personagem\semi frente.png" `
  -i "$RES\expressoes-sideview\tatu_curioso 02.png" `
  --aspect-ratio 16:9 `
  --resolution 1080p `
  -o json `
  --out ".\cena_parte1.mp4" `
  "Use the reference images for the 2D hand-drawn armadillo narrator. Single continuous shot in a warm cozy study room. The armadillo leans in curiously toward a floating glowing lightbulb doodle. No dialogue." | ConvertFrom-Json

# Turno 2 (estende mais 10s a partir do Turno 1)
gemini-api video `
  -m gemini-omni-1.2-flash `
  --previous-interaction-id $turn1.response_id `
  --out ".\cena_parte2.mp4" `
  "Extend this video smoothly in the same 2D hand-drawn style. The lightbulb doodle pops into colorful floating gears as the armadillo smiles proudly and points upward with his clawed hand. The upbeat acoustic music swells gently."
```

---

## 4. Gerar Nova Pose ou Expressão Faltante (ex.: `tatu_exausto_real.png`)

Use `gemini-nano-banana-3` com `--background transparent --output-mime-type image/png` para expandir o pack de assets mantendo o estilo idêntico:

```powershell
$RES = "$HOME\.gemini\config\skills\tatu-animacao\resources"

gemini-api image `
  -m gemini-nano-banana-3 `
  -i "$RES\full-personagem\semi frente.png" `
  -i "$RES\expressoes-sideview\tatu_desconfiado 02.png" `
  --background transparent `
  --output-mime-type image/png `
  --image-size 2K `
  --out "$RES\expressoes-sideview\tatu_exausto_real.png" `
  "Match the exact 2D hand-drawn cartoon illustration style, bold black ink outlines, grainy cel-shading texture, colors, and bust framing of the second reference image. Draw the same golden-ochre armadillo with round black glasses, red knotted neckerchief, beige t-shirt, and brown overalls looking completely exhausted: droopy half-closed tired eyes with light bags under them, slightly slumped shoulders, drooping ears, and a weary sighing expression. Transparent background, no drop shadow, no text."
```

---

## 5. Narração TTS do Tatu (`gemini-3.8-flash-tts`)

```powershell
gemini-api tts `
  -m gemini-3.8-flash-tts `
  --language pt-BR `
  --voice Puck `
  --out ".\narracao_tatu.wav" `
  "Olha só, parece mágica, mas é pura engenharia! Deixa eu te mostrar em trinta segundos como essa engrenagem funciona de verdade."
```

---

## 6. Trilha de Fundo Editorial (`lyria-4`)

```powershell
gemini-api music `
  -m lyria-4 `
  --out ".\trilha_tatu.mp3" `
  "Playful, cozy editorial YouTube explainer background music, warm acoustic guitar plucks, light marimba, soft brushed percussion, friendly and curious mood, 110 BPM, instrumental only, no vocals."
```
