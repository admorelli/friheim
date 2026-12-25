# Friheim — candidatos a contribuições upstream (PR)

Lista inicial compilada em 2026-12-25 a partir dos patches reais sobre cada
upstream (commits nos forks `admorelli/*` e diffs locais ainda não publicados
no PC, confirmados por leitura dos ficheiros e pelo `PROGRESS.md`; testes
citados são os registados nesse progresso). Nenhum PR/issue foi aberto a
partir desta lista — é só inventário e priorização para decisão do Allan.

Forks e upstreams:

| Fork Friheim | Upstream |
|---|---|
| `admorelli/friheim-client` | `kindraywind/rustnarok-client` |
| `admorelli/friheim-server` | `kindraywind/rathena` (branch `rustnarok`) |
| `admorelli/friheim-launcher` | `L1nkZ/rpatchur` |
| `admorelli/friheim-translation` | `llchrisll/ROenglishRE` |
| `admorelli/friheim-tools` | `zhaori96/ro-toolkit` |

## Regra de divulgação (obrigatória)

Qualquer PR, issue ou commit enviado para um projeto upstream declara sempre
a assistência de IA, sem exceção e sem a esconder em rodapés vagos. Frase
canónica:

> Prepared with AI assistance (Muse) and reviewed by the author.

A divulgação vai no corpo da descrição do PR/issue (e, quando o projeto o
aceitar, como trailer `Co-authored-by` ou nota no commit). O autor humano
(Allan) revê, testa e assume o patch antes de submeter; a IA não submete
nada em nome próprio.

### Modelo curto de descrição de PR

```markdown
## Problem
<o que está partido/desatualizado, com evidência: erro, versões, plataforma>

## Change
<o que o patch faz, em 2–4 linhas; o que deliberadamente NÃO faz>

## Tests
<comandos corridos e resultado; fixtures cobertas>

Prepared with AI assistance (Muse) and reviewed by the author.
```

## Tabela-resumo (ordenada por valor/risco)

| # | Título proposto (EN) | Upstream | Tamanho | Risco | Aceitação provável | Estado |
|---|---|---|---|---|---|---|
| 1 | Fix build on current Rust: disambiguate `advisory_lock::AdvisoryFileLock::try_lock` | L1nkZ/rpatchur | ~3 linhas | Mínimo | Alta | **preparado** — branch `pr/fix-try-lock` (`6ff6179`) no fork, testes 23/23, texto em `PR-TEXTS-rpatchur.md`, aberto em 2026-12-25 |
| 2 | gruf: drop nom/bincode/encoding, parse GRF/THOR with manual LE readers | L1nkZ/rpatchur | Médio | Baixo–médio (formato) | Média–alta | **preparado** — branch `pr/gruf-drop-nom-bincode-encoding` (`aeea319`) no fork, 17/17 testes gruf, texto em `PR-TEXTS-rpatchur.md`, aberto em 2026-12-25 |
| 3 | Update dependencies: reqwest 0.13 (rustls), clap 4, serde_yaml 0.9, edition 2021 | L1nkZ/rpatchur | Grande | Médio | Média | **preparado** — branch `pr/update-dependencies` (`5002c2b`, 3 commits testados sobre o commit do nº 1) no fork, 23/23 testes por commit, texto em `PR-TEXTS-rpatchur.md`, aberto em 2026-12-25 |
| 4 | Add Docker Compose self-hosting example for the rustnarok branch | kindraywind/rathena | ~180 linhas novas | Baixo | Média | candidato (genericizar antes) |
| 5 | Document a Setup-hook example for fetching pinned game data | L1nkZ/rpatchur | Pequeno (docs/exemplo) | Mínimo | Média | candidato (só exemplo genérico) |
| 6 | Release packaging: Flatpak/AppImage for Linux, dmg for macOS | kindraywind/rustnarok-client | ~140 linhas CI/packaging | Médio (não testado c/ GRF) | Média–baixa | candidato (issue primeiro) |
| 7 | Refresh Cargo.lock to latest compatible versions | kindraywind/rustnarok-client | Lockfile | Mínimo | Baixa–média (valor baixo) | candidato fraco |
| 8 | Bump wgpu 30 → 31 (TextureDescriptor field) | kindraywind/rustnarok-client | Pequeno, por fazer | Médio | Média | futuro (patch ainda não existe) |

---

## 1. Fix build on current Rust: disambiguate `advisory_lock::AdvisoryFileLock::try_lock`

- **Upstream:** `L1nkZ/rpatchur`
- **Problema:** em Rust atual, `std::fs::File::try_lock` (estabilizado depois
  do código de 2021) sombreia o método do trait `AdvisoryFileLock`; a chamada
  `lock_file.try_lock(FileLockMode::Exclusive)` deixa de compilar (E0061).
  Confirmado ao compilar o launcher em contentor Ubuntu 22.04 com Rust stable
  atual (2026-12-25).
- **Patch nosso:** qualificar as chamadas em `rpatchur/src/patcher/core.rs`:
  `<_ as advisory_lock::AdvisoryFileLock>::try_lock(&lock_file, …)` e o mesmo
  para `unlock` (3 sítios, linhas 86/122/170 na cópia local).
- **Tamanho/risco:** ~3 linhas, comportamento idêntico. Risco mínimo.
- **Testes:** workspace compila e 23/23 testes passam (17 gruf + 6 rpatchur)
  com o patch aplicado.
- **Estado:** preparado em 2026-12-25 — branch `pr/fix-try-lock` (`6ff6179`)
  sobre `master` upstream `21a5482`, pushed para `admorelli/friheim-launcher`,
  sem arrastar dependências. Testes reais no contentor (rustc 1.101.0):
  23/23, com bump temporário não commitado de openssl/openssl-sys só para a
  suite correr (o pin antigo não compila contra OpenSSL atual — declarado no
  texto do PR). Sem duplicado upstream (verificado 2026-12-25).
- **Próximo passo:** Allan aprovar o texto em `PR-TEXTS-rpatchur.md` e abrir
  o PR (primeiro dos três).

## 2. gruf: drop nom/bincode/encoding, parse GRF/THOR with manual LE readers

- **Upstream:** `L1nkZ/rpatchur` (crate `gruf`)
- **Problema:** `gruf` dependia de crates paradas/antigas: `nom 5.1`,
  `bincode 1.2`, `encoding 0.2`, `crc 1.8`, `thiserror 1.0`, `serde` derive —
  peso e risco de manutenção para parsers binários simples.
- **Patch nosso:** parsers/serialização manuais little-endian (formato GRF/THOR
  inalterado), `encoding_rs 0.8` no lugar de `encoding`, `crc 3`,
  `thiserror 2`, remoção de `nom`/`bincode`/`serde` do `gruf`, edition 2021,
  dev-deps atualizadas (`twox-hash 2`, `hex-literal 1`). Confirmado no
  `gruf/Cargo.toml` local: restam só `flate2`, `encoding_rs`, `crc`,
  `thiserror`.
- **Tamanho/risco:** médio (toca parsers de formato). Risco baixo–médio:
  mitigado por fixtures.
- **Testes:** 17 testes do `gruf` a passar, incluindo fixtures GRF
  1.02/1.03/2.0 e THOR e verificação CRC/integridade; `mkpatch` gera `.thor`
  válido (smoke test registado).
- **Estado:** preparado em 2026-12-25, após Allan entender e aprovar a
  preparação (pausa inicial levantada às 11:22 WET) — branch
  `pr/gruf-drop-nom-bincode-encoding` (`aeea319`) sobre `master` upstream,
  pushed para o fork. Testes reais no contentor: 17/17 gruf (fixtures
  GRF/THOR, CRC) + mkpatch a compilar. Texto honesto sobre a alternativa
  (atualizar o nom) em `PR-TEXTS-rpatchur.md`. Sem duplicado upstream.
- **Próximo passo:** Allan aprovar o texto e abrir o PR; se o maintainer
  preferir, parte-se em bumps mecânicos vs remoção de parsers.

## 3. Update dependencies: reqwest 0.13 (rustls), clap 4, serde_yaml 0.9, edition 2021

- **Upstream:** `L1nkZ/rpatchur` (`rpatchur` + `mkpatch`)
- **Problema:** dependências diretas de 2021: `reqwest 0.11` (arrastava
  OpenSSL — `openssl-sys 0.9.63` nem compila contra OpenSSL 4.1.1 do CachyOS;
  confirmado), `structopt 0.3`/clap 2, `serde_yaml 0.8`, `open 1.7`,
  `flume 0.10`, `simple_logger 1.11`, `tinyfiledialogs 3.3`, edition 2018.
- **Patch nosso:** `reqwest 0.13` com rustls/platform-verifier (OpenSSL sai
  do grafo), `clap 4` derive no lugar de `structopt`, `serde_yaml 0.9`,
  `open 5`, `flume 0.12`, `simple_logger 5`, `tinyfiledialogs 3.9`,
  `url 2.5`, `scopeguard 1.2`, `walkdir 3`, `httptest 0.16` (dev), edition
  2021, `resolver = "2"` no workspace. Confirmado nos `Cargo.toml` locais.
  `web-view 0.7.3` foi **mantido** deliberadamente: migração para wry/tao
  (WebKitGTK 4.1) é trabalho maior, avaliado e documentado, não feito — não
  entra neste PR.
- **Tamanho/risco:** grande em linhas (Cargo.lock + adaptações de API CLI/
  YAML). Risco médio: comportamento CLI deve manter-se; YAML de config é
  superfície de compatibilidade.
- **Testes:** build release em contentor OK (`rpatchur` 7,3 MB, `mkpatch`
  1,3 MB), 23/23 testes, incluindo download de 200 MiB via httptest com
  reqwest 0.13. Ressalva honesta para a descrição: o GUI continua a exigir
  `libwebkit2gtk-4.0` (não arranca nativo no CachyOS atual) — pré-existente,
  não regressão.
- **Estado:** preparado em 2026-12-25 — branch `pr/update-dependencies`
  (`5002c2b`) sobre o commit do nº 1 (stacked; sem ele não compila em Rust
  atual), pushed para o fork. Três commits lógicos, cada um testado no
  contentor com 23/23: (a) reqwest 0.13/rustls + open 5 + serde_yaml 0.9,
  (b) structopt→clap 4, (c) edition 2021/resolver 2/bumps mecânicos.
  OpenSSL C sai do grafo (resta openssl-probe). Texto referencia a issue
  #38 e nota que o PR #47 (dependabot openssl) fica obsoleto; oferece
  partir em PRs separados se o maintainer preferir. Sem duplicado upstream.
- **Próximo passo:** Allan aprovar o texto em `PR-TEXTS-rpatchur.md`; abrir
  depois do nº 1. Conflito esperado com o nº 2 só no `Cargo.lock`.

## 4. Add Docker Compose self-hosting example for the rustnarok branch

- **Upstream:** `kindraywind/rathena`, branch `rustnarok`
- **Problema:** a branch não traz forma pronta de subir login/char/map/web +
  MariaDB em contentores Linux; quem quer testar com o rustnarok-client monta
  tudo à mão.
- **Patch nosso:** `docker/Dockerfile.server` (30 linhas, binários Linux
  x86-64, user não-root), `docker/entrypoint.sh` (97 linhas), Compose com
  MariaDB 11.4, init SQL de `sql-files`, portas 6900/6121/5121/8888 só em
  `127.0.0.1`. Hoje vive no umbrella Friheim, não no fork do servidor.
- **Tamanho/risco:** ~180 linhas novas, zero alterações ao código C++.
  Risco baixo.
- **Testes:** imagem compilada e servidores arrancados localmente com portas
  verificadas (2026-12-25); HEALTHCHECK ignorado em formato OCI (aviso
  Podman) — declarar na descrição.
- **Estado:** candidato **após genericizar**: remover nome/defaults Friheim
  (`SERVER_NAME=Midgard Pure`, passwords de teste), parametrizar por `.env`.
  Sem isso é específico nosso e não deve ir.
- **Próximo passo:** versão genérica em branch do fork + PR para a branch
  `rustnarok` (não para o rAthena principal, onde não se aplica).

## 5. Document a Setup-hook example for fetching pinned game data

- **Upstream:** `L1nkZ/rpatchur`
- **Problema:** o rpatchur tem botão Setup (`setup.path/arguments`) mas nenhum
  exemplo de o usar para obter dados do jogo de forma reproduzível (download
  com retoma + verificação de hash + extração seletiva).
- **Patch nosso:** crate `friheim-fetch-data` (~490 linhas em 4 módulos:
  download com retoma Range, MD5/SHA1 pinados em manifesto TOML, extração
  seletiva 7z) + `examples/friheim/rpatchur.yml` a ligá-la ao Setup.
  Compilada e testada (3 testes, `--check` com exit 2 em pasta vazia,
  binário nativo OK).
- **Tamanho/risco:** a crate é específica Friheim (manifesto iRO arquivado,
  nome, destino `game-data/`) — **não** propor a crate ao upstream. O
  candidato é só um exemplo/documentação genérica do padrão Setup-hook.
- **Testes:** os da nossa tool; o exemplo em si é docs.
- **Estado:** candidato fraco/médio, apenas como exemplo genérico sem marca
  Friheim nem URL de dados.
- **Próximo passo:** decidir se vale o esforço; em alternativa, fica só nosso
  e documentado no umbrella.

## 6. Release packaging: Flatpak/AppImage for Linux, dmg for macOS

- **Upstream:** `kindraywind/rustnarok-client`
- **Problema:** releases upstream entregam Linux como `.tar.gz` (e zip
  Windows/macOS), fricção para jogadores Linux/macOS.
- **Patch nosso:** workflow de release alterado no fork (commit `2713fef`):
  Linux Flatpak + AppImage, Windows zip, macOS `.dmg` com `Friheim.app`;
  manifesto Flatpak + `.desktop` em `packaging/`. Sem dados do jogo incluídos.
- **Tamanho/risco:** ~140 linhas CI/packaging. Risco médio: **ainda não
  testado ponta a ponta com GRF real**, sem assinatura Windows/notarização
  macOS; branding Friheim em todo o lado.
- **Testes:** nenhum de runtime ainda — declarar isso. Upstream está ativo
  (PR #1635 recente), logo padrão de qualidade é mais alto.
- **Estado:** candidato **só depois de** (a) testar Flatpak/AppImage com dados
  reais e (b) desmarcar (app-id/nomes parametrizáveis). Antes disso, abrir
  issue a perguntar interesse é o passo certo.
- **Próximo passo:** issue de proposta com divulgação de IA; PR apenas com
  sinal verde e testes reais.

## 7. Refresh Cargo.lock to latest compatible versions

- **Upstream:** `kindraywind/rustnarok-client`
- **Problema:** lockfile atrás das versões compatíveis mais altas.
- **Patch nosso:** `cargo update` completo (70 pacotes transitivos, 321→315
  pacotes), sem tocar `Cargo.toml`; build release OK (31,0 MB). Só
  `Cargo.lock` alterado localmente, sem push.
- **Tamanho/risco:** lockfile apenas, risco mínimo.
- **Testes:** build release no PC.
- **Estado:** candidato fraco — valor baixo para um upstream ativo que
  atualiza dependências sozinho; pode ser ruído. Só vale se agrupado com
  algo substantivo ou se o lockfile upstream estiver mesmo velho na altura.
- **Próximo passo:** provavelmente não submeter isolado.

## 8. Bump wgpu 30 → 31 (TextureDescriptor field) — futuro

- **Upstream:** `kindraywind/rustnarok-client`
- **Problema:** `wgpu 31.0.1` acrescenta o campo
  `texture_binding_view_dimension` a `TextureDescriptor`; o cliente não
  compila (4× E0063 em `render.rs`/`world.rs`, confirmado 2026-12-25).
  Revertido para wgpu 30 no nosso lado.
- **Patch:** ainda não existe — é trabalho futuro de adaptação nos 4 sítios.
  Idem `objc2`/`objc2-app-kit`/`objc2-foundation` (macOS-only, alinhados com
  winit 0.30.13; bump recusado por não ser verificável em Linux).
- **Estado:** futuro. Se formos nós a fazer o bump wgpu 31, é um PR genuíno e
  bem-vindo em princípio; até lá, no máximo uma issue a registar o bloqueio
  com o erro exato.
- **Próximo passo:** nenhum agora; reavaliar quando o cliente estiver a
  correr com dados reais.

---

## Não candidatos — fica só no Friheim

| Item | Porquê |
|---|---|
| Nome/marca Friheim, `clientinfo.xml` para Midgard Pure, banner/assets | Identidade nossa, sem valor upstream |
| Auction House moderna / Market UI / UI SDK (plugins) | Desenho Friheim, ainda em TODO; servidor autoritativo é decisão nossa |
| Teleporter com desbloqueio | Regra de gameplay Friheim |
| Modelo económico (créditos, anti-P2W, anti-abuso) | Decisões de servidor Friheim |
| `friheim-fetch-data` como crate + manifesto iRO arquivado (archive.org, hashes pinados) | Específico: fonte/versão escolhida por nós; só o padrão genérico é candidato (nº 5) |
| `versions.lock.json`, `setup.sh`/`verify-versions.sh`, checklist, AGENTS.md com regras Friheim | Orquestração dos nossos forks |
| Conta local de teste, `.env` com passwords, defaults `s1`/`p1` | Nunca sai da máquina local |
| Tradução (`ROenglishRE`) e tools (`ro-toolkit`) | Sem alterações nossas até agora — nada para propor; se um dia corrigirmos strings/ferramentas, entra nesta lista |
| Remoção de release do servidor / self-hosting por git | Decisão de distribuição Friheim, não patch upstream |

## Método e limites desta lista

- Confirmado por leitura direta: `Cargo.toml` locais vs upstream limpo
  (launcher/gruf/mkpatch), chamadas `try_lock`/`unlock` em `core.rs`,
  estrutura da `friheim-fetch-data`, workflow de packaging no clone do fork,
  tamanhos dos ficheiros Docker/Compose no umbrella.
- Builds/testes citados vêm do `PROGRESS.md` de 2026-12-25 (cliente release
  OK; launcher 23/23; fetch-data 3 testes), não foram reexecutados para esta
  lista.
- Duplicados verificados em 2026-12-25 para o rpatchur: nenhum equivalente
  aos nº 1–3 (PR #47 dependabot openssl aberto e issue #38 libssl são
  relacionados, referenciados no texto do nº 3). Para os restantes itens,
  verificar antes de submeter.
- Probabilidades de aceitação são estimativas pela atividade/tamanho de cada
  upstream, não factos.
