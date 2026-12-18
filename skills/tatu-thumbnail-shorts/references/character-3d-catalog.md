# Catálogo do Personagem Tatu 3D (`resources/`)

Este catálogo documenta os **9 renders 3D oficiais** do personagem **Tatu**, extraídos da pasta `3d` e padronizados com nomes semânticos em [`../resources/`](../resources/).

---

## 1. Âncora de Identidade Visual 3D (Character Anchor)

Inclua (ou adapte) este bloco em **todo prompt de geração de thumbnail** para garantir consistência de modelo, textura e vestuário:

```text
The anthropomorphic armadillo character from the reference image(s), rendered in soft Pixar/Illumination-style 3D animation with tactile subsurface skin and matte textured fabrics: warm golden-ochre skin with subtle pebble scales on forearms, distinctive banded brown-and-ochre armored shell and striped tail, large pointy ears with peach-orange inner ears, thin round black-framed glasses, warm red neckerchief tied in a knot around the neck, beige short-sleeve shirt, and dark brown distressed canvas overalls with a leather chest pocket, brass buttons, and stitched square fabric patches on both knees.
```

### Detalhes que NUNCA podem mudar
- **Óculos:** redondos, armação preta fina (nunca quadrados, nunca óculos escuros salvo se o tema pedir explicitamente).
- **Lenço:** vermelho vivo amarrado com nó frontal no pescoço.
- **Macacão:** marrom escuro de lona texturizada com bolso de couro no peito, dois botões de latão e remendos costurados nos dois joelhos.
- **Casco e cauda:** faixas alternadas de ocre dourado e marrom terroso com textura orgânica levemente fosca.
- **Estilo 3D:** animação estilizada de alta qualidade (iluminação global suave, sombras de contato ricas, texturas táteis — **não** fotorrealista assustador nem 2D plano).

---

## 2. Catálogo Completo de Poses e Ângulos (`resources/`)

| Arquivo | Pose / Expressão | Ângulo | Melhor Uso em Thumbnails de Shorts |
| :--- | :--- | :--- | :--- |
| [`chocado.png`](../resources/chocado.png) | Olhos arregalados, boca escancarada, braços abertos com garras espalhadas | 3/4 frente (esquerda) | **Campeão de CTR.** Ganchos de choque, fatos inacreditáveis, "ISSO É REAL?!", fenômenos extremos, plot twists. |
| [`curioso.png`](../resources/curioso.png) | Olhos grandes curiosos, sobrancelhas erguidas, dedo tocando o focinho/queixo pensativo | 3/4 frente (esquerda) | Perguntas intrigantes ("POR QUE...?"), ciência, enigmas, mistérios naturais. |
| [`explicando.png`](../resources/explicando.png) | Sorridente, boca aberta falando animado, dedo indicador direito levantado, mão esquerda na cintura | 3/4 frente (esquerda) | Curiosidades educativas ("VOCÊ SABIA?"), listas rápidas, descobertas divertidas, dicas. |
| [`cetico.png`](../resources/cetico.png) | Braços cruzados, olhos semicerrados, sobrancelha arqueada, sorriso irônico de canto | 3/4 frente (esquerda) | Desmistificação ("MITO OU VERDADE?", "A MENTIRA SOBRE..."), comparações, ironia. |
| [`desconfiado.png`](../resources/desconfiado.png) | Sobrancelhas franzidas, expressão séria/brava, dedo direito apontando para a esquerda | 3/4 frente (esquerda) | Alertas, erros comuns ("NUNCA FAÇA ISSO!"), denúncias curiosas, "A CULPA É DISSO!". |
| [`neutro.png`](../resources/neutro.png) | Sorriso simpático relaxado, braços soltos ao lado do corpo | 3/4 frente (esquerda) | Referência base canônica. Ideal como **2ª imagem de referência** para reforçar a fidelidade do corpo inteiro e rosto. |
| [`lado.png`](../resources/lado.png) | Perfil esquerdo completo, sorrindo simpático | Perfil lateral (90° esquerda) | Composições com **regra do olhar**: Tatu na lateral direita olhando diretamente para um objeto/fenômeno gigante à esquerda. |
| [`semi-costas.png`](../resources/semi-costas.png) | Rosto de perfil sorrindo com o casco listrado em destaque | 3/4 traseiro | Tatu observando um cenário épico, mapa gigante, planeta, cidade ou horizonte à frente. |
| [`costas.png`](../resources/costas.png) | Costas completas mostrando casco, alças do macacão, nó do lenço e cauda | Costas (180°) | Mistério ou escala monumental: Tatu pequeno/médio de costas encarando um fenômeno gigantesco (ex.: tsunami, vulcão, buraco negro). |

---

## 3. Regra de Ouro para Combinar Referências

1. **1 imagem (padrão rápido):** passe apenas a pose que melhor representa a emoção do tema (ex.: `chocado.png`).
2. **2 imagens (máxima fidelidade):** passe `[pose_emocao.png, neutro.png]` — a 1ª define a expressão/pose dramática e a 2ª reforça proporções e detalhes do macacão/rosto.
3. **Referência de costas + cena épica:** passe `[costas.png, semi-costas.png]` para preservar as faixas exatas do casco e as alças do macacão.
4. **Vinculação natural no prompt:** sempre referencie as imagens em linguagem natural pela ordem (`"Use the first reference image for the armadillo character's exact 3D design, outfit, and shocked expression..."`). **Nunca** use tags depreciadas como `<IMAGE_REF_1>`.
