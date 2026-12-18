# Playbook de Thumbnails para YouTube Shorts (9:16)

Um Short no YouTube aparece em **dois contextos críticos**:
1. **Feed / Grade do Canal / Pesquisa (miniatura vertical `9:16` bem pequena)** — precisa ser legível em menos de 0,5 segundo na tela de um celular.
2. **Player do Shorts (tela cheia `9:16` com overlays de UI)** — botões de like/comentário/compartilhar à direita e título/canal nos ~20% inferiores.

---

## 1. Mapa de Zonas Seguras (Layout `9:16`)

Divida o quadro vertical em **3 faixas claras**:

```text
+----------------------------------+  0%
|  [A] ZONA DE GANCHO / TÍTULO     |
|  Texto curto opcional (2-4 pal.) |  <- 6% a 24%: livre de UI, máxima leitura!
|  ou elemento visual de impacto   |
+----------------------------------+ 25%
|                                  |
|  [B] ZONA NOBRE (HERÓI + TEMA)   |
|  - Elemento principal do tema    |  <- 25% a 78%: onde o olho bate primeiro!
|  - Personagem Tatu 3D em         |     Evite colocar rosto/texto colado na
|    close-up ou plano médio       |     borda direita (15% direita = ícones UI)
|    (rosto bem grande e legível!) |
|                                  |
+----------------------------------+ 78%
|  [C] ZONA DE UI DO YOUTUBE       |
|  (apenas corpo inferior/fundo    |  <- 78% a 100%: coberta pelo nome do canal
|   limpo; NUNCA coloque texto!)   |     e título do Short.
+----------------------------------+ 100%
```

### Regras Inegociáveis de Composição
- **Close-up / Plano Médio vence corpo inteiro:** na miniatura de celular, um Tatu de corpo inteiro fica minúsculo. Enquadre o Tatu do peito/cintura para cima ocupando **45% a 60%** da altura do quadro, com a expressão facial super nítida.
- **Separação Figura × Fundo (Pop 3D):** use **rim light** (luz de recorte) colorida nas bordas do casco, orelhas e óculos do Tatu + leve **depth of field** (fundo suavemente desfocado) para o personagem saltar da tela.
- **Contraste de Cores Complementares:** o Tatu é predominantemente **quente** (ocre dourado, marrom, lenço vermelho). Fundos em **azul profundo, ciano, roxo cinematográfico, verde esmeralda ou contraste quente/frio (laranja × azul gelo)** fazem o personagem explodir visualmente!
- **Máximo de 2 elementos visuais principais:** `Tatu 3D` + `1 símbolo/cenário icônico do tema`. Poluição visual mata o CTR.
- **Texto curto (opcional, recomendado):**
  - No máximo **2 a 4 palavras** em caixa alta (ex.: `"POR QUE NÃO NEVA?"`, `"ISSO DÓI DEMAIS!"`, `"MITO OU VERDADE?"`).
  - Fonte bold/impactante branca ou amarela (`#FFE033`) com contorno preto grosso e sombra projetada, posicionada no **terço superior (8%–22%)**.
  - Se o usuário preferir adicionar tipografia depois (Canva/Photoshop/FFmpeg), passe `--sem-texto` e instrua explicitamente: `"No text, no letters, no watermarks; leave clean negative space in the top 22% for title overlay."`

---

## 2. Matriz Tema → Pose → Paleta → Conceito Visual

| Tipo de Tema | Pose Recomendada | Paleta / Iluminação | Ideia de Composição |
| :--- | :--- | :--- | :--- |
| **Fato chocante / "Não acredito!"** | `chocado.png` | Azul elétrico + luz quente de recorte | Tatu em close-up na metade inferior-esquerda olhando boquiaberto para o fenômeno gigante acima/à direita (ex.: nevasca no Cristo Redentor, meteoro, raio). |
| **Pergunta científica ("Por que...?")** | `curioso.png` | Ciano/azul-marinho + brilho dourado | Tatu pensativo segurando/olhando para um objeto 3D brilhante flutuando (ex.: músculo com raio elétrico, planeta Terra congelado, átomo). |
| **Mito vs. Verdade / Desmascarando** | `cetico.png` | Split-tone (vermelho × verde ou frio × quente) | Tatu de braços cruzados olhando com desdém para um ícone popular sendo quebrado ou riscado ao fundo. |
| **Alerta / Erro comum ("Nunca faça!")** | `desconfiado.png` | Vermelho/âmbar dramático + sombras profundas | Tatu apontando diretamente para o objeto/hábito perigoso com destaque luminoso. |
| **Curiosidade divertida ("Você sabia?")** | `explicando.png` | Céu vibrante / estúdio colorido / sunburst suave | Tatu animado apontando para cima, onde flutua o objeto/mapa/miniatura 3D do tema. |
| **Escala épica / Mistério** | `semi-costas.png` ou `costas.png` | Cinematográfico dramático (backlighting épico) | Tatu visto de costas/3-4 olhando para uma estrutura ou fenômeno colossal à frente. |

---

## 3. Fórmula Padrão de Prompt (Copie e Adapte)

```text
Vertical 9:16 YouTube Shorts thumbnail, ultra-crisp stylized 3D animation (Pixar/Illumination quality), high-contrast viral CTR composition.

SUBJECT: Use the first reference image for the anthropomorphic armadillo character's exact 3D model, textured golden-ochre skin, banded brown-and-ochre shell, round black glasses, red knotted neckerchief, beige shirt, patched brown canvas overalls, and [EXPRESSÃO] facial expression (keep character identity 100% faithful; if a second reference image is provided, preserve facial proportions and outfit details from it). Frame him in a dynamic medium close-up from the waist up, positioned in the lower-center/left safe area so his face and expression are large and immediately readable on a small phone screen.

THEME & SCENE: [DESCRIÇÃO CONCRETA E VISUAL DO TEMA DO VÍDEO — 1 elemento principal icônico em 3D atrás/acima dele, interagindo com a cena].

LIGHTING & DEPTH: Dramatic cinematic lighting with a strong bright rim light separating the armadillo's ears, glasses, and shell from the background; rich color contrast (cool vibrant background vs warm character tones); shallow depth of field keeping the armadillo razor-sharp.

TEXT & SAFE ZONES: [SE COM TEXTO: Bold, ultra-legible 3D YouTube Shorts title text at the top safe area (top 10%-22%) reading "[TEXTO EM PT-BR]" in heavy uppercase yellow-and-white Impact-style lettering with thick black outline and drop shadow, perfectly spelled in Brazilian Portuguese.] [SE SEM TEXTO: No text, no letters, no logos, no watermarks; leave clean uncluttered negative space in the top 22% for title overlay.] Keep the bottom 20% and far-right 15% free of critical details or text to respect YouTube Shorts UI overlays.
```

---

## 4. Exemplos Prontos (Prompt + Referência)

### Exemplo 1 — Tema: "Por que não neva no Brasil?"
- **Referências:** `resources/chocado.png` (+ `resources/neutro.png` opcional)
- **Texto sugerido:** `"NEVE NO BRASIL?!"`
- **Cenário:** O Tatu 3D em close-up chocado com flocos de neve caindo nos seus óculos e lenço, tendo ao fundo uma miniatura 3D estilizada do Brasil dividida dramaticamente ao meio — sol escaldante tropical de um lado e uma nevasca azul-gelo com boneco de neve do outro.

### Exemplo 2 — Tema: "Por que sentimos cãibra?"
- **Referências:** `resources/curioso.png`
- **Texto sugerido:** `"POR QUE DÁ CÃIBRA?"`
- **Cenário:** O Tatu 3D pensativo em close-up, enquanto acima dele flutua uma representação 3D didática e limpa de uma panturrilha/músculo estilizado brilhando com um raio elétrico amarelo-neon em um fundo azul-petróleo profundo.

### Exemplo 3 — Tema: "A mentira sobre beber 2 litros de água"
- **Referências:** `resources/cetico.png`
- **Texto sugerido:** `"ISSO É MITO?"`
- **Cenário:** O Tatu 3D de braços cruzados com expressão cética olhando para uma garrafa de água 3D gigante translúcida com um grande ponto de interrogação luminoso ao lado, iluminação dramática ciano e laranja.
