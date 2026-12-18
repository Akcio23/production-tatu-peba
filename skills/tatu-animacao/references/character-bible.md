# Bíblia Visual do Personagem — Tatu

## 1. Identidade & Personalidade
- **Papel:** Narrador explicativo bem-humorado (estilo canal de YouTube / Reels didático).
- **Tom:** Curioso, expressivo, um pouco irônico quando algo é absurdo (`cetico` / `desconfiado`), empolgado ao ensinar (`explicando` / `curioso`) e dramático na medida certa (`chocado`).
- **Estilo visual:** Ilustração 2D cartoon editorial / animação indie, com **contornos pretos grossos feitos à mão (ink lineart)**, pintura plana com sombreamento cel suave e **textura granulada/desgastada sutil** (especialmente na carapaça e no macacão).

---

## 2. Anatomia, Vestimenta e Paleta

| Elemento | Descrição fiel aos assets | Cores de referência |
|---|---|---|
| **Pelo / Pele** | Ocre / amarelo-dourado quente, pequenos tufos de pelo nas bochechas e braços | `#F2B649` / `#E59F38` |
| **Listras (focinho, cabeça, carapaça e cauda)** | Faixas alternadas marrom-canela e amarelo-dourado | `#A66D46` e `#F2B649` |
| **Focinho & Bochechas** | Ponta do focinho rosada com duas narinas pretas; bochechas coradas | `#E98B72` |
| **Orelhas** | Grandes e pontudas; interior pêssego/salmão quente | `#DF805B` |
| **Óculos** | Redondos grandes de armação preta grossa com reflexo sutil cinza-claro nas lentes | `#141414` e `#D9DEE3` |
| **Lenço** | Bandana/lenço vermelho-tijolo amarrado com nó no pescoço e duas pontas caídas | `#C94632` |
| **Camiseta** | Manga curta bege/areia por baixo do macacão | `#C7AE91` |
| **Macacão** | Marrom-terra desgastado com alças de botão, bolso frontal rasgado/costurado e **dois remendos quadrados costurados nos joelhos** | `#6B5849` e remendos `#825542` |
| **Mãos e Pés** | 3 garras creme pontudas em cada mão e em cada pé | `#E8D4B4` |
| **Carapaça** | Arredondada nas costas com placa superior/inferior texturizada e faixas centrais | `#D99E4E` / `#9E6640` |

---

## 3. Character & Stage Anchor Prompt (copiar nos prompts de IA)

Use este bloco em inglês no início ou meio dos prompts do `gemini-omni-1.2-flash` e `gemini-nano-banana-3` para travar tanto o personagem quanto a direção de arte oficial do vídeo-base:

```text
2D hand-drawn cartoon explainer animation at 24fps with crisp black ink outlines, subtle grainy vintage storybook texture, and warm cel shading — strictly 2D editorial illustration style, never 3D CGI. The character is the golden-ochre armadillo narrator from the reference images: round black-rimmed glasses, tall pointed ears with peach inner ears, striped snout and banded shell on his back, red knotted neckerchief, beige short-sleeve t-shirt under worn brown overalls with stitched square knee patches, and three cream claws per hand/foot. Composition: fixed wide camera shot with the armadillo standing on a grassy olive-ochre hilltop in the right third of the frame, facing 3/4 left, while the left and center two-thirds of the sky and landscape act as an animated explanatory visual stage over rolling warm sepia-brown countryside hills, tiny cozy houses with glowing windows, rounded trees, and wooden utility poles.
```

---

## 4. Direção de Arte, Composição e Movimento (Vídeo-Base Oficial)

Referências salvas em `resources/reference-video/`:
- `tatu_base_10s.mp4` (`1280x720`, `24 fps`, `10s`, com áudio PT-BR) — vídeo completo de referência.
- `tatu_motion_ref_3s.mp4` (`3s`, recorte otimizado) — **use este arquivo como vídeo-referência (`-i`) em novas gerações R2V no `gemini-omni-1.2-flash`**, pois o modelo performa melhor com clipes de referência de ~3 segundos.

### Regras de Encenação do Tatu
1. **Regra dos Terços (Palco Fixo):**
   - **Terço direito:** Tatu em plano inteiro sobre uma colina verde-oliva/ocre, corpo em 3/4 voltado para a esquerda, ocupando ~65–70% da altura da tela.
   - **Dois terços esquerdos:** Céu amplo funcionando como "quadro didático vivo" onde surgem diagramas, fenômenos científicos, silhuetas, partículas ou ícones animados.
   - **Horizonte inferior:** Vilarejo rural acolhedor em camadas de colinas sépia/marrom, casinhas com janelas iluminadas, árvores estilizadas e postes de madeira com fios.
2. **Estrutura Narrativa de 10s (Fórmula "Contraste → Virada"):**
   - **`[0-5s]` Premissa / Problema:** Céu em tom mais fechado ou dramático (ex.: marrom-noturno estrelado) mostrando a primeira metade do conceito; Tatu apresenta com mãos abertas e depois **aponta com o dedo indicador direito** para o diagrama à esquerda.
   - **`[5-10s]` Revelação / Explicação:** Transição mágica suave no céu (ex.: abre para azul-acinzentado vintage `#7A939C` com feixes de luz e elementos animados); Tatu abre os dois braços com entusiasmo e fecha com postura calma e olhar cúmplice/irônico.
3. **Atuação & Lip-Sync:**
   - Câmera **estática** (sem cortes de cena); o dinamismo vem da atuação expressiva do Tatu e das transformações no céu atrás dele.
   - Sincronia labial clara em **Português do Brasil (PT-BR)**, piscadas naturais, sobrancelhas móveis e gestos de mãos bem marcados.
4. **Identidade Sonora:**
   - **Voz:** Masculina brasileira, calorosa, amigável, ritmo de contador de histórias didático e curioso.
   - **Trilha + SFX:** Trilha suave de descoberta/curiosidade científica ao fundo + efeitos sutis (whoosh, brilho, estalo leve) sincronizados exatamente na virada visual dos 5 segundos.

---

## 5. Catálogo Completo dos Assets (`resources/`)

### Corpo Inteiro (`resources/full-personagem/`)
| Arquivo | Ângulo / Direção | Melhor uso |
|---|---|---|
| `frente.png` | Frontal (0°), sorrindo | Abertura, fala direta pra câmera |
| `semi frente.png` | 3/4 olhando para a esquerda, mão esquerda levantada | Apresentador padrão (YouTube/Reels) |
| `lado.png` | Perfil esquerdo (90°), parado | Caminhada, entrada/saída de cena |
| `semi costas.png` | 3/4 de costas olhando para a esquerda | Virando para quadro/tela ao fundo |
| `costas.png` | Costas (180°), mostra toda a carapaça e cauda | Plano por cima do ombro, saída de cena |

### Expressões — Variação Frontal / 3/4 (`resources/expressoes-variation/`)
| Arquivo | Direção do rosto | Expressão real |
|---|---|---|
| `tatu_explicando.png` | Frontal | Sorridente, boca aberta explicando com entusiasmo |
| `tatu_chocado.png` | Frontal | Olhos arregalados, orelhas abaixadas para os lados, boca aberta em choque |
| `tatu_curioso.png` | 3/4 olhando para a direita | Olhos brilhantes, sorriso leve interessado |
| `tatu_cetico.png` | 3/4 olhando para a esquerda | Olhos semicerrados, sobrancelha arqueada, sorriso irônico |
| `tatu_desconfiado.png` | 3/4 olhando para a direita | Sobrancelhas franzidas, olhar de canto, boca para baixo |

### Expressões — Sideview 3/4 Esquerda (`resources/expressoes-sideview/`)
| Arquivo | Direção do rosto | Expressão real |
|---|---|---|
| `tatu_explicando 02.png` | 3/4 olhando para a esquerda | Sorridente, boca aberta explicando |
| `tatu_curioso 02.png` | 3/4 olhando para a esquerda | Sorriso fechado, olhar atento e curioso |
| `tatu_cetico 02.png` | 3/4 olhando para a esquerda | Olhos semicerrados, sobrancelha arqueada, sorriso sarcástico |
| `tatu_desconfiado 02.png` | 3/4 olhando para a esquerda | Sobrancelha franzida, olhar desconfiado, boca séria |
| `tatu_chocado 02.png` | 3/4 olhando para a esquerda | Olhos arregalados, boca aberta em susto |
| `tatu_exausto 02.png` | ⚠️ **DUPLICADO** | **Atenção:** este arquivo contém a mesma imagem de `tatu_explicando 02.png`. Não usar para cansaço; gere uma versão real com `gemini-nano-banana-3`. |
