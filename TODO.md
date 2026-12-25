# Friheim — TODO

Atualizado: 2026-12-25

## Agora

- [ ] Confirmar arranque do **Midgard Pure** com MariaDB no Podman e testar as portas 6900, 6121, 5121 e 8888.
- [ ] Recolher logs de login/char/map/web e corrigir configuração ou entrypoint se necessário.
- [ ] Compilar e testar o cliente Linux.
- [ ] Ligar o cliente ao servidor local usando dados do jogo fornecidos por Allan (`data.grf` compatível e, opcionalmente, `data/`, `System/` e `BGM/`). Não commitar dados do jogo.

## Arquitetura de plugins e repos — desenhar, não implementar ainda

- [ ] Desenhar a arquitetura de plugins de UI e a divisão de repositórios.
  - `friheim-client`: fork do rustnarok-client apenas com o host de plugins.
  - `friheim-ui-sdk`: traits e tipos estáveis para registar janelas, desenhar, receber input/eventos e pedir dados ao host.
  - `friheim-market-ui`: janela da Auction House em git próprio, consumida como crate compilada e versionada.
  - `friheim-server`: fork do rAthena com módulos autoritativos da Friheim.
  - `friheim-launcher`: distribuição e atualização de cliente e plugins.
- [ ] Definir a fronteira de segurança: plugin emite intenções; nunca acede a socket, credenciais ou estado bruto do jogo.
- [ ] Definir versionamento do SDK e compatibilidade entre cliente, plugins e protocolo do servidor.
- [ ] Avaliar evolução futura para plugins WASM com sandbox, sem bloquear a primeira versão compilada.
- [ ] Registar que o add-on atual do rustnarok-client não serve para UI: é um processo externo JSON que só recebe chat colorido de NPC e responde com whispers.

## Auction House

- [ ] Desenhar a Auction House moderna que substitui alt vending: preço fixo, buy orders, montra por conta, stacks, pesquisa e histórico de preços.
- [ ] Reaproveitar apenas a base útil do Auction System legacy do rAthena: escrow, expiração e entrega por mail.
- [ ] Definir limites por conta, taxas em zeny, duração dos anúncios e regras para itens ligados à conta.
- [ ] Desligar vending/autotrade apenas quando a Auction House estiver funcional.

## Teleporter

- [ ] Curar a lista de cidades principais.
- [ ] Curar entradas de dungeon, sem interiores, pisos avançados ou salas de MVP.
- [ ] Curar fields comuns de leveling.
- [ ] Implementar desbloqueio por descoberta na conta.
- [ ] Definir custo em zeny por distância/nível.
- [ ] Bloquear atalhos para WoE, instâncias, mapas de quest e requisitos de acesso por cumprir.

## Decisões de desenho ainda abertas

- [ ] O que o pagamento opcional compra, sem vender poder.
- [ ] Se créditos ganhos em jogo podem comprar itens de poder da antiga cash shop.
- [ ] Tradabilidade de créditos e de itens comprados com créditos.
- [ ] Teto semanal de créditos eficazes, catch-up e ponderação por dificuldade.
- [ ] Rates exatas do Midgard Pure dentro da faixa Pure 1–5x.
- [ ] Episódio/conteúdo alvo e grau de proximidade ao kRO/iRO atual.
- [ ] Língua principal do servidor e da comunidade.

## Testar o launcher do zero (pedido de Allan, 2026-12-25 — para mais tarde)

- [ ] Guia passo-a-passo de teste do launcher a partir de instalação limpa: obter launcher, Setup descarrega dados pinados (friheim-fetch-data, manifesto+hash), Play arranca o cliente Rust, login no servidor local.
- [ ] Bloqueio atual: GUI rpatchur não arranca nativo no CachyOS sem libwebkit2gtk-4.0 (compila e passa testes no contentor Ubuntu 22.04). Vias possíveis a avaliar: atualizar web-view→wry/tao (WebKitGTK 4.1), correr GUI em contentor com ecrã, ou substituir a UI do launcher; entretanto o caminho testável é a tool CLI que o botão Setup executaria.

## Packaging: só o launcher é instalável (decisão de Allan, 2026-12-25 — depois da verificação de login)

- [ ] O pack instalável é só do launcher: Flatpak/AppImage Linux, zip Windows, dmg macOS, nunca tar.gz. Não empacotar o cliente dentro do launcher.
- [ ] No primeiro arranque/Setup, o launcher descarrega em paralelo (1) o binário do cliente Friheim da release pinada e (2) os GRF/dados pinados via friheim-fetch-data; verifica hashes de ambos e só depois habilita Play.
- [ ] Isto substitui/ajusta o packaging anterior do cliente como download separado (Flatpak/AppImage/zip/dmg do cliente) — rever quando executar.

## Launcher auto-atualizável (desenho de Allan, 2026-12-25 — depois da verificação)

- [ ] Manifesto de release assinado (Ed25519/minisign): versão, URLs, tamanhos e SHA-256 por plataforma; verificação no arranque.
- [ ] Download em paralelo com cliente/GRF quando aplicável; staging em pasta separada; helper pequeno faz a troca de binários com o launcher fechado e relança; rollback se o novo binário falhar o arranque; nunca atualizar com o jogo a correr; canais stable/beta depois (YAGNI).
- [ ] Por formato: Flatpak atualiza pelo repositório Flatpak; AppImage via AppImageUpdate/zsync ou troca do ficheiro; zip Windows portátil via helper (exe em uso não se substitui a si próprio); dmg macOS via troca do .app, com assinatura/notarização a tratar.
- [ ] Cliente e dados têm manifestos próprios pinados, separados do launcher.

## Assets UI próprios Friheim (decisão Allan, 2026-12-25)

- [x] Inventário das 506 imagens UI em falta + gerador procedural + sistema de design em friheim-assets/ui/ (clone visual da UI recente, arte original por código, sem copiar assets Gravity).
- [x] Protótipo select_character_ver3 (36 imagens) gerado e instalado como overlay local reversível no PC. Aguardar aprovação visual de Allan antes de push.
- [ ] Gerar make_character_ver2 (124), depois basic_interface/statuswnd/inventory/menu_icon (46), navigation_interface3 (113), refining_renewal/grade_enchant/itemreform (121) e restantes pastas menores (53+2), medindo dimensões no layout do cliente por pasta.
- [ ] Tabelas Lua em falta (8): tabelas Friheim mínimas/autorais por sistema que o servidor realmente oferece; não gerar como arte.
- [x] Alinhamento de versões (avaliado 2026-12-25, superseded pelo pin 20250402 + iRO Dec-25-2026): antes manter PACKETVER 20220406; dados pinados são iRO dez.2018 (arquivo de 2023), não alinhar para baixo. Depois do gameplay provado, avaliar pin de dados mais recentes (kRO 2024 testados upstream ou iRO atual) em teste A/B reversível com manifesto/hash novos antes de trocar o pin principal.

## Alvo de versão máxima (Allan, 2026-12-25)
- [x] A/B reversível (concluído 2026-12-25, ver PROGRESS.md): servidor PACKETVER 20250402 (define em src/custom/defines_pre.hpp, obfuscation off mantido) + cliente packetver 20250402 + dados iRO mais recentes (iRO-Client-Dec-25-2026) em game-data-next/, sem tocar no pin atual.
- [x] Validar no A/B (login/char/mapa/andar/tutorial/OpenKore/UI/hashes provados; falta teste visual Allan + tradução contra System novo): login/char/mapa, andar, tutorial, OpenKore (adaptar serverType local), UI assets próprios (confirmar quais pastas os dados novos já trazem), tradução, hashes/manifesto/versions.lock.json novos.
- [x] Trocar pin principal para 20250402 + iRO Dec-25-2026 (aprovado por Allan 2026-12-25 13:29 e executado: servidor principal recompilado, game-data/ promovido, dados 2018 em game-data-2018/ para rollback, manifesto/lock novos, OpenKore login/char/mapa na stack principal; falta teste visual Allan com run-client.sh e revalidar tradução contra System novo); stretch 20260820 apenas se houver ganho real (hoje é só número, thresholds param em 20250402).

## Patch server Friheim (decisão Allan, 2026-12-25)
- [x] Desenho recomendado aceite: patch server só entrega ficheiros nossos (assets UI, overlays, cliente/launcher, manifestos assinados com URLs oficiais+hashes). Nunca hospedar/redistribuir GRF/System/BGM/zip oficial nem patches delta que reconstruam ficheiros Gravity.
- [x] Teste patcher com URL local simulada (127.0.0.1:18765, temporária, desligada no fim): friheim-fetch-data descarregou 2,4 GiB em 5s (total 18,6s com hash+extração, 200 ficheiros/2,6 GiB), overlay nosso verificado por SHA-256, mkpatch gerou .thor só com ficheiros nossos (433 B), re-execução idempotente. GUI rpatchur continua bloqueada no CachyOS sem libwebkit2gtk-4.0.
- [ ] Produção: manifesto assinado Ed25519/minisign, canais stable/beta, rollback, auto-update launcher com helper, hospedagem/CDN só dos nossos ficheiros.

## Launcher Flatpak + stack futura (Allan, 2026-12-25)
- [x] Patcher/launcher em Flatpak: org.friheim.Launcher, runtime GNOME 50, bundle de teste Friheim-Launcher.flatpak (2.832.872 B, SHA-256 aa924a86…91114) em ~/Muse-Workspace/ro-vanilla/, instalado user e smoke/Setup local provados; GUI gráfica por confirmar por Allan (muse-runner sem display).
- [x] Dependência presa subida: web-view 0.7 (webkit2gtk-4.0 removido) -> wry 0.58/tao 0.38 (webkit2gtk-4.1/libsoup-3), ponte external.invoke mantida, testes 27/27.
- [ ] Allan testar GUI contra patch server local: contentores friheim-patch-server (:18767) e friheim-iro-test-mirror (:18768) a correr; flatpak install --user --reinstall ~/Muse-Workspace/ro-vanilla/Friheim-Launcher.flatpak && flatpak run org.friheim.Launcher → Setup (aplica .thor + cliente/dados) → Play. Bundle 2,9 MB SHA-256 f9ecec66…adb67e. Document portal não é necessário; muse-shared deve ser grupo suplementar, nunca primário (causa do erro bwrap 2026-12-25); --no-documents-portal é só contorno.
- [ ] AppImage Linux, zip Windows, dmg macOS do launcher; auto-update: Flatpak via repo remoto Friheim (bundle side-loaded não auto-atualiza), restantes formatos via manifesto assinado+helper+rollback.
- [ ] Direção futura (Allan 13:16): continuar a subir dependências do launcher e avaliar livrar-se do webview usando stack equivalente à do cliente Rust (winit/wgpu/UI nativa Rust, crates partilhadas com friheim-client/friheim-ui-sdk). Trade-offs: elimina WebKitGTK/GTK e a UI web (index_url/patch server HTML), unifica design system e packaging com o cliente, mas é reescrita da apresentação do launcher (janela, progresso, login, diálogos) e perde reutilização de páginas web do patch server; fazer só quando ui-sdk estabilizar, mantendo BLL/DML do patcher intactas.

- [x] Patch server em Podman (Allan 13:27): launcher/patch-server/ + contentor local 127.0.0.1:18767, manifesto Ed25519 assinado fora do contentor, pin 20250402 + iRO Dec-25-2026, prova Setup dentro do Flatpak. Produção (hosting/CDN, chave real, repo Flatpak) por decidir.
