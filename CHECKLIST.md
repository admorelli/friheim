# Friheim — checklist até ao primeiro login

Estado em 2026-12-25.

## Feito

- [x] Conceito definido: Renewal próximo do kRO, sem pay-to-win, pagamento opcional sem subscrição
- [x] Nome da família e primeiro servidor: Friheim — Midgard Pure
- [x] Ritmos definidos: Pure 1–5x, Swift 6–20x, Storm 50–100x
- [x] Decisões de desenho: Auction House substitui alt vending; teleporter limitado com desbloqueio; anti-abuso suave
- [x] Repositórios públicos criados/forkados: friheim, friheim-client, friheim-server, friheim-launcher, friheim-tools, friheim-translation, friheim-ui-sdk, friheim-market-ui, friheim-assets
- [x] Umbrella publicado com README, TODO, design e Docker Compose; sem release do servidor
- [x] Assets nossos publicados em friheim-assets, sem dados da Gravity
- [x] Plugins criados como repos de arquitetura/TODO, sem implementação ainda
- [x] Versões lockadas em versions.lock.json: commits de cliente/servidor/launcher/tradução/tools, PACKETVER 20220406, toolchain Rust e digest MariaDB
- [x] Servidor compilado como imagem Docker/Podman Linux
- [x] MariaDB + servidor arrancados localmente no PC
- [x] Portas locais verificadas abertas: 6900 login, 6121 char, 5121 map, 8888 web
- [x] Cliente Rust compilado em release no PC
- [x] clientinfo.xml local criado para 127.0.0.1:6900, PACKETVER 20220406
- [x] Tradução inglesa Renewal ligada localmente em data/ + System/
- [x] Script local run-client.sh preparado
- [x] Packaging do cliente definido sem tar.gz: Linux Flatpak + AppImage, Windows zip, macOS dmg

## Falta para o primeiro login

- [ ] Obter data.grf oficial kRO/iRO por fonte oficial ou instalação do jogador
- [ ] Registar no versions.lock.json a fonte, tamanho e SHA-256 do data.grf verificado
- [ ] Colocar data.grf em game-data/data.grf no PC
- [ ] Opcional: colocar BGM oficial em game-data/BGM
- [x] Criar conta local de teste no servidor (`allan`, GM local)
- [ ] Arrancar o cliente com run-client.sh
- [ ] Confirmar que chega à janela de login sem crash
- [ ] Fazer login com a conta de teste
- [ ] Confirmar seleção de servidor Midgard Pure
- [ ] Criar/selecionar personagem
- [ ] Entrar no mapa e confirmar movimento/chat básico
- [ ] Registar resultado, logs e qualquer crash

## Depois do primeiro login

- [x] Release do servidor removida; downloads são só do cliente
- [ ] Configurar launcher para detetar/baixar dados oficiais e aplicar patches Friheim
- [ ] Desenhar e implementar friheim-ui-sdk
- [ ] Desenhar e implementar Auction House + friheim-market-ui
- [ ] Implementar teleporter limitado
- [ ] Fechar modelo económico: pagamento opcional, créditos, tetos e tradabilidade
