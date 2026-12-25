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
