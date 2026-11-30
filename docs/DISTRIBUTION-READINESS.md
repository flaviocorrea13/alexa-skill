# Checklist de prontidão para distribuição

**Data:** 29 de novembro de 2026\
**Versão:** `0.2.0` (na `main`, não publicada)\
**Decisão:** **PREPARAÇÃO AVANÇADA, PUBLICAÇÃO PENDENTE.** O último commit
funcional da `0.2.0` é `9efd72b` (integração e testes; CI `46273045654`, 5/5) e
o commit documental revisado é `db5e3b8` (CI `46332248149`, 5/5). O add-on não
teve alteração funcional após o squash `1be69a8`. A publicação formal ainda
depende de tag e GitHub Release, com autorização explícita do mantenedor, e das
pendências listadas abaixo: `aarch64`, backup/restauração, atualização pela
loja, options flow/reauth E2E, WAF externo, screenshots, instalação via HACS,
`brand/icon.png` e catálogo padrão do HACS.

Cada item abaixo tem estado e evidência. Documentação existente não conta como
teste executado.

| # | Item | Estado | Evidência | O que falta |
|---|---|---|---|---|
| 1 | Auditoria das Etapas 1, 2 e 3 | **CONCLUÍDO** | matriz de validação e auditoria interna registrada no plano de publicação (mantido fora do PR) | — |
| 2 | Bloqueios críticos resolvidos | **CONCLUÍDO** | CI, Hassfest e HACS Action (com ignores) aprovados; nenhum bloqueador crítico de segurança nos artefatos revisados. As pendências de distribuição (tag/Release, loja, HACS, `aarch64`/backup) continuam listadas abaixo | Revalidar após alterações |
| 3 | README público revisado | **CONCLUÍDO** | `README.md` reestruturado | — |
| 4 | Documentação técnica coerente | **CONCLUÍDO** | `DOCS.md`, `AGENTS.md` e `docs/` revisados | Repetir após cada mudança funcional |
| 5 | CHANGELOG atualizado | **CONCLUÍDO** | `CHANGELOG.md` com `0.2.0` (não publicado), painel, licença Lit e validações | Publicar após validação |
| 6 | Versões consistentes | **CONCLUÍDO** | `config.yaml`, `manifest.json` e CHANGELOG em `0.2.0`; validadas por `scripts/validate_repo.py` | — |
| 7 | Manifestos validados | **CONCLUÍDO** | Hassfest oficial aprovado nos runs `45983936564` (PR), `46273045654` (código) e `46332248149` (documentação) | — |
| 8 | CI configurada e executada | **CONCLUÍDO** | 5 jobs aprovados no run `46273045654` (código, commit `9efd72b`) e no run `46332248149` (documentação, commit `db5e3b8`); histórico do PR em `45995177713` (commit `7dc9f0e`) | — |
| 9 | Testes automatizados executados | **CONCLUÍDO** | **113 testes e 47 subtestes** no run `45983936564` (commit `0a92454`); 38 testes de frontend; 112/1/47 no Windows suplementar | — |
| 10 | Hassfest validado | **CONCLUÍDO** | jobs `hassfest` aprovados nos runs `45983936564`, `46273045654` e `46332248149` | — |
| 11 | Requisitos HACS verificados | **PARCIAL** | HACS Action aprovada com ignores `brands`, `description`, `issues`, `topics` | `brand/icon.png`, descrição/topics, release e Action sem ignores para o catálogo padrão |
| 12 | Repositório de add-ons validado | **PARCIAL** | metadados validados; tag/digest upstream confirmada no GHCR com `linux/amd64` e `linux/arm64`; `0.2.0` instalada/testada em HA real | Atualização `0.1.1 → 0.2.0` pela loja e `aarch64` |
| 13 | Arquiteturas documentadas | **CONCLUÍDO** | `amd64` e `aarch64` em `config.yaml`; matriz distingue declaração, índice OCI e execução | `aarch64` não executado |
| 14 | Segurança revisada | **CONCLUÍDO** | validador de segredos/LF/links; actions fixadas por SHA; exposição documentada | Repetir antes de cada release |
| 15 | Screenshots reais disponíveis | **PENDENTE** | `docs/images/README.md` lista as capturas | Capturas ainda não adicionadas |
| 16 | Rascunho de Release preparado | **CONCLUÍDO** | `docs/releases/RELEASE-DRAFT.md` | Publicação não autorizada |
| 17 | Instruções de suporte disponíveis | **CONCLUÍDO** | README, templates de issue e `DOCS.md` | — |
| 18 | Testes manuais | **PARCIAL** | seis cenários funcionais aprovados pelo usuário em HA real | backup/restauração, `aarch64`, atualização pela loja, options flow/reauth, WAF externo |

## CI do código `0.2.0`

| Item | Resultado |
|---|---|
| Run | [46273045654](https://github.com/flaviocorrea13/alexa-skill/actions/runs/46273045654) |
| Commit | `9efd72ba6e54d5e593ed9ab81422c287ff563700` |
| Evento / branch | `push` / `main` |
| Resultado geral | **success — 5/5 jobs** |
| Repository and add-on validation | **Sucesso** |
| Integration tests (Home Assistant harness) | **Sucesso** (contagem não registrada nesta execução) |
| Frontend build | **Sucesso** |
| Hassfest | **Sucesso** |
| HACS validation | **Sucesso** (com ignores `brands`, `description`, `issues`, `topics`) |

O commit documental `db5e3b8` passou nos cinco jobs do run `46332248149`; ele
não altera o código e não é usado para contagens.

## CI do PR #1 — histórico

| Item | Resultado |
|---|---|
| Run final do PR | [45995177713](https://github.com/flaviocorrea13/alexa-skill/actions/runs/45995177713) |
| Commit do run final | `7dc9f0e738f7f998580a08306b00c80be0360e9f` |
| Resultado do run final | **success — 5/5 jobs** |
| Run com contagens | [45983936564](https://github.com/flaviocorrea13/alexa-skill/actions/runs/45983936564) |
| Commit do run com contagens | `0a92454e728bb6a3957abddc4406506b63440c00` |
| Integration tests (Linux, Python 3.14.10, HA 2026.10.4) | **Sucesso — 113 testes, 47 subtestes** |
| Frontend build | **Sucesso — 38 testes, typecheck, build e bundle reproduzível** |

A execução `46273045654` comprova a CI no commit de código `9efd72b`. As
contagens de testes são da execução do PR `45983936564`, não da execução atual.

## Validação local complementar

| Comando | Resultado |
|---|---|
| `python scripts/validate_repo.py` | **PASSOU** (2 avisos: screenshots e `brand/icon.png`) |
| `ruff check .` / `ruff format --check .` | **PASSOU** |
| `python -m unittest tests.test_addon_options` | **16 OK**, 1 pulo POSIX |
| `.venv\Scripts\python.exe -m unittest tests.test_integration_helpers` | **64 OK** |
| `.venv\Scripts\python.exe -m pytest -q -p winsocket` | **112 passed, 1 skipped, 47 subtests** |
| `npm run typecheck` / `npm test` | **OK / 38 passed** |
| `pytest tests/test_config_flow.py -q -p winsocket` | **6 passed** |
| `python scripts/run_hassfest_subset.py --core-path <HA Core 2026.10.4>` | **10 plugins, 0 erros** |
| `actionlint .github/workflows/ci.yml` | **PASSOU** (actionlint 1.7.12, 0 erros) |
| `python -m compileall -q ...` / `bash -n run.sh` | **PASSOU** |
| Consulta read-only ao GHCR | digest confere; índice `linux/amd64` e `linux/arm64` |

**Limitação:** a execução local no Windows usou shims `fcntl`/`resource` e
sockets habilitados, mantidos fora do repositório. Ela é suplementar; a
validação Linux oficial foi concluída no CI. O pulo é a asserção de permissão
POSIX.

**Avisos tratados:** a autenticação básica passou a usar
`aiohttp.encode_basic_auth` com cabeçalho `Authorization`, removendo a
depreciação do `aiohttp.BasicAuth`; `actions/checkout` e
`actions/setup-python` foram atualizados para versões Node 24 (v7).

## HACS e distribuição do add-on

### Instalação manual da integração (sem HACS)

Copiar `custom_components/alexa_ma_skill/` para
`/config/custom_components/alexa_ma_skill` e reiniciar o Home Assistant.

### Instalação pelo HACS (repositório personalizado)

Adicionar `https://github.com/flaviocorrea13/alexa-skill` como repositório
personalizado da categoria **Integração**. O `hacs.json` e o manifesto são
conformes com o schema do HACS. A **HACS Action foi executada com sucesso** nos
runs `45983936564` (PR) e `46273045654` (main), **com os ignores `brands`,
`description`, `issues` e `topics`** — isso valida os arquivos, não o catálogo
oficial. Não há tag/Release publicada e a instalação por HACS **não foi
testada**; o comportamento sem Releases precisa de confirmação em ambiente
real.

A partir do Home Assistant 2026.11, o HACS é distribuído como **Marketplace**;
os nomes de menu podem variar. A instalação por repositório personalizado
continua sendo o caminho suportado pelo projeto.

### Requisitos para eventual inclusão no catálogo padrão

Não solicitada. Segundo a documentação oficial do HACS, antes de avaliar:

- HACS Action aprovada **sem ignores**;
- Hassfest aprovado;
- ao menos uma **Release completa** publicada;
- descrição, topics e issues habilitados no GitHub;
- **brand assets**: `custom_components/alexa_ma_skill/brand/icon.png` (ou o
  domínio em `home-assistant/brands`);
- licença reconhecida e histórico de manutenção;
- confirmação das regras vigentes na data da solicitação.

Hoje faltam `brand/icon.png`, uma Release publicada, descrição e topics no
GitHub e a execução da HACS Action sem ignores. O nome do repositório
(`alexa-skill`) também difere do domínio (`alexa_ma_skill`); isso não impede o
repositório personalizado, mas é um ponto a confirmar antes do catálogo padrão.

### Distribuição do add-on

O add-on é distribuído pelo repositório de add-ons declarado em
`repository.yaml`. `config.yaml`, portas, schema, arquiteturas e Dockerfile
foram validados localmente; a tag/digest da imagem upstream foi confirmada no
GHCR. A `0.2.0` foi instalada e testada em Home Assistant real; a atualização
`0.1.1 → 0.2.0` pela loja ainda não foi executada.

A `0.2.0` está na `main` (commit `1be69a8`) e o manifesto declara essa versão. A
loja de add-ons lê a `main` e passa a oferecer a `0.2.0`, mas o fluxo de
instalação/atualização pela loja ainda não foi testado. Não há tag nem Release
publicada; a instalação pelo HACS personalizado **não foi testada** e o
comportamento sem Releases permanece pendente de confirmação. Para repetir os
testes em ambiente isolado, o add-on **local** e a integração copiada continuam
sendo o caminho descrito em
[`HAOS-TEST-PLAN.md`](HAOS-TEST-PLAN.md).

## Pendências para a publicação

1. **Tag e GitHub Release.** O PR #1 foi mesclado por squash em `1be69a8`
   (28/11/2026) e a `0.2.0` está na `main`, mas ainda não há tag nem Release
   publicada. Publicar exige autorização explícita do mantenedor.
2. **Backup e restauração não testados na `0.2.0`.**
3. **`aarch64` sem execução real.**
4. **Atualização `0.1.1 → 0.2.0` pela loja não executada.**
5. **Options flow e reauth sem teste end-to-end dedicado.**
6. **`brand/icon.png` ausente, descrição/topics do GitHub vazios e nenhuma
   Release publicada** (requisitos do catálogo padrão, não do repositório
   personalizado), além da HACS Action atual usar ignores.
7. **Screenshots reais não capturadas.**
8. **Instalação via HACS personalizado não testada**; não há tag/Release para
   servir de versão publicada.
9. **Execução da HACS Action sem ignores** ainda não realizada.

## O que não bloqueia a preparação

- README, DOCS, AGENTS, CHANGELOG e documentos de distribuição estão atualizados.
- CI, Hassfest e HACS Action aprovados no código (run `46273045654`, commit
  `9efd72b`, 5/5 jobs) e na documentação (run `46332248149`, commit `db5e3b8`,
  5/5 jobs); as contagens de 113 testes Linux, 47 subtests e 38 testes de
  frontend são do run `45983936564` (commit `0a92454`).
- Os seis cenários funcionais principais foram aprovados em Home Assistant real.
- O validador local cobre metadados, versões, links, LF, segredos e regras de
  tradução equivalentes às que mais quebram o Hassfest.
- O rascunho de Release pode ser revisado antes da publicação.

## Próximo passo permitido

Criar a tag e a GitHub Release `v0.2.0` com autorização explícita do mantenedor.
Depois, testar a instalação via HACS personalizado e a atualização pela loja.
Antes do anúncio público amplo, concluir as validações de `aarch64`,
backup/restauração, options flow/reauth e as capturas de tela; para o catálogo
padrão, adicionar `brand/icon.png`, descrição/topics e rodar a HACS Action sem
ignores.
