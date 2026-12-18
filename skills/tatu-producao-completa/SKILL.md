---
name: tatu-producao-completa
description: >-
  Workflow completo ponta a ponta para produzir um YouTube Short 3D do personagem Tatu usando
  run_workflow: (1) cria a pasta do tema com tatu-organizador-projeto e gera o roteiro de 60s com
  roteiro-shorts, (2) PAUSA obrigatoriamente para aprovação humana do roteiro, (3) após aprovação,
  produz o vídeo 3D 9:16 com tatu-format-video-3d, (4) gera a thumbnail 3D 9:16 com
  tatu-thumbnail-shorts e (5) organiza e audita todos os arquivos dentro da pasta do tema. Use
  sempre que o usuário pedir para produzir um vídeo/Short completo do Tatu ou rodar o workflow
  completo (roteiro -> vídeo 3D -> thumbnail -> organização).
---

# Tatu Produção Completa — Workflow Orquestrado com Aprovação de Roteiro

Esta skill coordena 4 skills em sequência estrita, garantindo **organização total em pasta única por tema** e **aprovação obrigatória do roteiro** antes de gastar créditos na geração de vídeo 3D e thumbnail:

1. [`tatu-organizador-projeto`](../tatu-organizador-projeto/SKILL.md) — cria `projects/<tema>/` (`projects/como-surge-a-neve/`) e mantém tudo organizado.
2. [`roteiro-shorts`](../roteiro-shorts/SKILL.md) — cria `projects/<tema>/roteiro.md` (60s).
3. **CHECKPOINT HUMANO OBRIGATÓRIO** — apresenta `roteiro.md` ao usuário e aguarda aprovação explícita.
4. [`tatu-format-video-3d`](../tatu-format-video-3d/SKILL.md) — converte o roteiro aprovado em `projects/<tema>/roteiro_3d.json`, gera `projects/<tema>/<tema>_9x16.mp4` (`work_3d/`) e valida QA.
5. [`tatu-thumbnail-shorts`](../tatu-thumbnail-shorts/SKILL.md) — cria `projects/<tema>/thumbnail_9x16.png` alinhada ao mesmo cenário/figurino do vídeo e valida QA.
6. [`tatu-organizador-projeto`](../tatu-organizador-projeto/SKILL.md) — varre arquivos soltos e audita todos os entregáveis na pasta do tema.

> **Scripts `run_workflow` desta skill:**
> - Etapa 1 (pasta + roteiro): [`scripts/etapa1_roteiro.py`](./scripts/etapa1_roteiro.py)
> - Etapa 2 (vídeo 3D + thumbnail + auditoria pós-aprovação): [`scripts/etapa2_producao_3d.py`](./scripts/etapa2_producao_3d.py)

---

## Procedimento Passo a Passo para o Agente

### Passo 1 — Conferir pré-requisitos rápidos
Antes de iniciar a produção paga (ou logo no início), verifique se a CLI Gemini está autenticada (skill `gemini-api-cli`):
```powershell
gemini-api whoami
```
Se não estiver autenticada ou sem `GEMINI_API_KEY`, avise o usuário (você ainda pode rodar a Etapa 1 de roteiro ou usar `dry_run: true`).

---

### Passo 2 — Rodar Etapa 1 (Pasta do Tema + Roteiro) via `run_workflow`
Chame a ferramenta `run_workflow` passando `ScriptPath` com o caminho absoluto de `skills/tatu-producao-completa/scripts/etapa1_roteiro.py` e:
```json
{
  "tema": "<tema pedido pelo usuário>",
  "observacoes": "<instruções extras do usuário, se houver>"
}
```

O workflow vai:
1. Rodar `tatu-organizador-projeto/scripts/organizar_projeto.py init --tema "<tema>"` criando `projects/<slug-do-tema>/` no workspace.
2. Acionar um agente seguindo `skills/roteiro-shorts/SKILL.md` para gravar `projects/<slug-do-tema>/roteiro.md`.
3. Retornar os caminhos da pasta do projeto, o texto do roteiro, e sugestões de cenário e figurino 3D para o Tatu.

---

### Passo 3 — CHECKPOINT OBRIGATÓRIO: Aprovação do Roteiro (PARE AQUI!)
**REGRA INVIOLÁVEL:** Nunca dispare a Etapa 2 sem aprovação explícita do usuário!

1. Leia `projects/<slug-do-tema>/roteiro.md` e exiba o roteiro completo para o usuário no chat (junto com o cenário e figurino sugeridos para o Tatu 3D e o caminho da pasta `projects/<slug-do-tema>/`).
2. Pergunte claramente:
   - Se o roteiro está **aprovado** para seguir para o vídeo 3D + thumbnail;
   - Se deseja **alterar** alguma fala, cena, cenário ou figurino;
   - Se prefere rodar primeiro em modo teste (`dry_run: true`) ou já gerar o vídeo 3D + thumbnail completos.
3. Caso o usuário peça ajustes: edite `projects/<slug-do-tema>/roteiro.md` e peça aprovação novamente antes de seguir.

---

### Passo 4 — Rodar Etapa 2 (Vídeo 3D → Thumbnail 3D → Organização) via `run_workflow`
Somente **após aprovação explícita** do usuário, chame `run_workflow` passando `ScriptPath` com o caminho absoluto de `skills/tatu-producao-completa/scripts/etapa2_producao_3d.py` e:
```json
{
  "tema": "<tema>",
  "cenario_tema": "<cenário aprovado>",
  "figurino_tatu": "<figurino aprovado>",
  "dry_run": false
}
```
*(Use `"dry_run": true` se o usuário quiser validar prompts, JSON e comandos sem gastar créditos.)*

O workflow executará **3 fases sequenciais**:
1. **Vídeo 3D (`tatu-format-video-3d`)**: gera `projects/<slug>/roteiro_3d.json`, executa `build_tatu_short_3d.py` com `--work-dir projects/<slug>/work_3d` e `--out projects/<slug>/<slug>_9x16.mp4`, e valida `ffprobe` + `contact_sheet_3d_9x16.png`.
2. **Thumbnail 3D (`tatu-thumbnail-shorts`)**: gera `projects/<slug>/thumbnail_9x16.png` combinando múltiplos modelos 3D (`resources/`) + `img-reference/`, alinhada ao cenário/figurino do vídeo, com QA visual obrigatório.
3. **Organização e Auditoria (`tatu-organizador-projeto`)**: executa `organize --scan-root` (garantindo que nenhum arquivo ficou solto na raiz ou em `projects/`) e `audit` para confirmar que todos os entregáveis estão dentro de `projects/<slug>/`.

---

### Passo 5 — Entrega Final ao Usuário
Ao concluir a Etapa 2, apresente um resumo limpo com links clicáveis para todos os arquivos dentro de `projects/<slug-do-tema>/`:
- Roteiro: `projects/<slug>/roteiro.md`
- Roteiro 3D JSON: `projects/<slug>/roteiro_3d.json`
- Vídeo 3D 9:16: `projects/<slug>/<slug>_9x16.mp4`
- Thumbnail 3D 9:16: `projects/<slug>/thumbnail_9x16.png`
- Resultado do QA (`ffprobe`, folha de contato, QA da thumbnail e auditoria de organização).
