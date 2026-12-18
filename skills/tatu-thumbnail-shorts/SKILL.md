---
name: tatu-thumbnail-shorts
description: >-
  Gera thumbnails verticais (9:16) de alto CTR para YouTube Shorts combinando os modelos 3D
  oficiais do personagem Tatu (pasta resources/) com o tema do vídeo usando Gemini Nano Banana 3
  (via gemini-api CLI, script Python com google-genai SDK ou subagente image-generator). Use esta
  skill sempre que o usuário pedir uma thumbnail, capa ou miniatura 3D para YouTube Shorts, Reels
  ou TikTok com o personagem Tatu (ou outro modelo de personagem + tema de vídeo).
---

# Tatu Thumbnail Shorts (3D) — Guia Operacional para Agentes

Esta skill ensina qualquer agente a transformar **um modelo 3D do personagem** (`resources/`) + **o tema do vídeo** em uma **thumbnail vertical `9:16` de alto CTR** para YouTube Shorts, pronta para celular e respeitando as zonas seguras da interface do YouTube.

> **Arquivos de apoio (carregue sob demanda):**
> - Catálogo das 9 poses/ângulos 3D + âncora visual do Tatu: [`references/character-3d-catalog.md`](./references/character-3d-catalog.md)
> - Regras de composição 9:16, zonas seguras, psicologia de CTR e exemplos de prompt: [`references/thumbnail-playbook.md`](./references/thumbnail-playbook.md)
> - Script gerador pronto (Python + `google-genai` SDK): [`scripts/generate_thumbnail.py`](./scripts/generate_thumbnail.py)
> - Modelos 3D oficiais (9 poses/ângulos): [`resources/`](./resources/)

---

## Como o Agente Deve Usar Esta Skill (Passo a Passo)

### Passo 1 — Extrair os 4 inputs do pedido do usuário
Antes de gerar, identifique (ou proponha rapidamente se o usuário não especificou):
1. **Tema do vídeo:** assunto central (ex.: *"Por que não neva no Brasil?"*, *"Por que sentimos cãibra?"*).
2. **Emoção / Gancho visual:** choque, curiosidade, explicação, ceticismo/mito ou alerta.
3. **Texto curto no topo (opcional):** máximo de **2 a 4 palavras** em CAIXA ALTA em PT-BR (ex.: `"NEVE NO BRASIL?!"`) — ou modo `--sem-texto` se o usuário for diagramar a tipografia fora.
4. **Proporção e saída:** padrão `9:16` (`2K`, PNG) para YouTube Shorts (também suporta `16:9` se o usuário pedir capa horizontal).

### Passo 2 — Selecionar o modelo 3D em `resources/`
Escolha **1 pose principal** (e opcionalmente `neutro.png` como 2ª referência para reforçar fidelidade):

| Intenção do Tema | Arquivo em `resources/` |
| :--- | :--- |
| Choque, surpresa, "ISSO É REAL?!" (maior CTR) | `chocado.png` |
| Pergunta intrigante ("POR QUE...?", ciência, mistério) | `curioso.png` |
| Curiosidade divertida ("VOCÊ SABIA?", dica rápida) | `explicando.png` |
| Mito vs. verdade, ironia, "A MENTIRA SOBRE..." | `cetico.png` |
| Alerta, erro comum, "NUNCA FAÇA ISSO!" | `desconfiado.png` |
| Referência base neutra / reforço de consistência | `neutro.png` |
| Olhando para um objeto gigante à esquerda | `lado.png` |
| Observando cenário épico / horizonte | `semi-costas.png` ou `costas.png` |

> Se o usuário fornecer **outro personagem** (fora do Tatu), passe o caminho da imagem dele via `--ref-file` no script ou `-i` na CLI, mantendo a mesma estrutura de composição 9:16.

### Passo 3 — Projetar a cena respeitando as Zonas Seguras do Shorts
Leia [`references/thumbnail-playbook.md`](./references/thumbnail-playbook.md) se precisar de fórmulas e exemplos, e siga sempre estas 4 regras:
- **Enquadramento:** plano médio / close-up (da cintura/peito para cima) com o rosto do Tatu grande e expressivo no centro-inferior/esquerda.
- **1 símbolo visual forte do tema:** coloque o elemento principal do tema (ex.: Brasil dividido entre sol e neve, músculo com raio elétrico) atrás/acima do Tatu — evite poluição visual.
- **Separação 3D:** contraste de cor (fundo frio/vibrante contra o Tatu quente ocre/vermelho) + **rim light** forte + fundo levemente desfocado.
- **Zonas seguras:** texto curto apenas no **terço superior (8%–22%)**; nunca coloque texto ou rosto nos **20% inferiores** nem nos **15% da borda direita** (cobertos pela UI do YouTube Shorts).

### Passo 4 — Gerar a Thumbnail (Escolha o melhor caminho disponível)

#### Caminho A — Via `gemini-api` CLI (Recomendado quando instalada)
Verifique antes com `gemini-api whoami`. Sempre valide com `--dry-run` se tiver dúvida nos parâmetros:

```powershell
gemini-api image `
  "Vertical 9:16 YouTube Shorts thumbnail, Pixar-style 3D animation. Use the first reference image for the armadillo's exact 3D model, round black glasses, red neckerchief, brown patched overalls, and shocked expression, and the second image to keep facial proportions faithful. Medium close-up from waist up in lower-left safe zone; dramatic stylized 3D Brazil map split between tropical sun and blizzard snow behind him, snowflakes on his glasses, bright blue rim light. Top safe area (10%-22%) bold uppercase yellow/white text 'NEVE NO BRASIL?!' with thick black outline. Keep bottom 20% and right 15% free of text." `
  -m gemini-nano-banana-3 `
  -i ".\explainer-video\skills\tatu-thumbnail-shorts\resources\chocado.png" `
  -i ".\explainer-video\skills\tatu-thumbnail-shorts\resources\neutro.png" `
  --aspect-ratio 9:16 `
  --image-size 2K `
  --output-mime-type image/png `
  --out ".\thumb_neve_brasil.png"
```

#### Caminho B — Via Script Python da Skill (Pronto para rodar com `google-genai`)
Ideal quando `gemini-api` CLI não está no `PATH` ou para automatizar em lote. **Sempre rode `--dry-run` primeiro** para revisar o prompt montado:

```powershell
# 1) Validar sem gastar créditos:
python ".\explainer-video\skills\tatu-thumbnail-shorts\scripts\generate_thumbnail.py" `
  --tema "Por que não neva no Brasil?" `
  --cena "Um mapa 3D estilizado do Brasil atrás do tatu dividido dramaticamente entre sol tropical escaldante de um lado e uma nevasca azul-gelo com flocos de neve caindo nos óculos do tatu do outro" `
  --pose chocado `
  --ref-extra neutro `
  --titulo "NEVE NO BRASIL?!" `
  --out ".\thumb_neve_brasil.png" `
  --dry-run

# 2) Gerar a imagem (requer GEMINI_API_KEY configurada):
python ".\explainer-video\skills\tatu-thumbnail-shorts\scripts\generate_thumbnail.py" `
  --tema "Por que não neva no Brasil?" `
  --cena "Um mapa 3D estilizado do Brasil atrás do tatu dividido dramaticamente entre sol tropical escaldante de um lado e uma nevasca azul-gelo com flocos de neve caindo nos óculos do tatu do outro" `
  --pose chocado `
  --ref-extra neutro `
  --titulo "NEVE NO BRASIL?!" `
  --out ".\thumb_neve_brasil.png"
```

Para gerar **sem texto** (deixando espaço livre no topo), troque `--titulo "..."` por `--sem-texto`.
Para **ajustar/refinar** a thumbnail gerada sem perder a composição, reutilize o `Interaction ID` impresso pelo script:

```powershell
python ".\explainer-video\skills\tatu-thumbnail-shorts\scripts\generate_thumbnail.py" `
  --previous-interaction-id "<INTERACTION_ID>" `
  --prompt-custom "Deixe o título amarelo 20% maior no topo e aumente o brilho azul de recorte no casco do tatu." `
  --out ".\thumb_neve_brasil_v2.png"
```

#### Caminho C — Via Subagente `image-generator` (Ambiente Antigravity)
Se preferir delegar a geração visual diretamente ao subagente `image-generator` (Nano Banana):
1. Informe no prompt do subagente o **caminho absoluto** do arquivo escolhido em `resources/` (ex.: `c:\Users\Pedro PC\Desktop\Teste video\explainer-video\skills\tatu-thumbnail-shorts\resources\chocado.png`).
2. Passe a **Âncora 3D** + **Tema & Cena** + **Proporção `9:16`** + **Regras de Zona Segura** (de `references/thumbnail-playbook.md`).
3. Especifique o caminho exato de salvamento dentro do workspace.

### Passo 5 — QA Visual Obrigatório (Antes de Entregar)
Depois de gerar a thumbnail, o agente **DEVE** inspecionar a imagem gerada (ex.: lendo o arquivo de imagem gerado) e verificar:
1. **Fidelidade do Tatu 3D:** óculos redondos pretos, lenço vermelho, macacão marrom remendado e casco listrado estão intactos?
2. **Teste da Miniatura:** a expressão facial e o símbolo do tema são entendidos instantaneamente mesmo reduzidos ao tamanho de um selo no celular?
3. **Ortografia PT-BR:** se houver texto, todas as palavras e acentos estão 100% corretos (sem letras duplicadas ou borradas)?
4. **Zonas Seguras:** nenhum texto ou olho do personagem invade os 20% inferiores nem os 15% da borda direita?

Se qualquer item falhar, faça uma edição multi-turn (`--previous-interaction-id`) corrigindo apenas o ponto específico — não jogue fora uma boa composição à toa!
