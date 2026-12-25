# Friheim — Midgard Pure

Estado: conceito em clarificação e implementação inicial, 2026-12-25.

## Promessa

Experiência vanilla próxima do kRO, free e sem pay-to-win. Progressão ganha-se a jogar; dinheiro real não compra poder.

Família Friheim, por ritmo: **Pure** (Vanilla, 1–5x), **Swift** (Mid, 6–20x) e **Storm** (High, 50–100x). O primeiro servidor é **Midgard Pure**.

## Modelo económico clarificado

- Pagamento opcional, sem subscrição.
- Para planeamento financeiro, Allan quer considerar todos os utilizadores como pagantes.
- Créditos de cash shop ganham-se de forma consistente através do conteúdo, distribuídos globalmente pelo jogo e ponderados pela dificuldade.
- Ainda por decidir: o que o pagamento opcional compra exatamente; se os créditos podem comprar itens de poder da antiga cash shop; tradabilidade dos créditos e dos itens comprados com créditos.
- Recomendação registada: pagamento opcional apenas para cosméticos/apoio e conveniência não competitiva; créditos apenas ganhos em jogo, ligados à conta e não negociáveis; teto semanal de créditos eficazes com catch-up, em vez de limitar horas de jogo.

## Multi-conta: anti-abuso suave

Decisão de Allan: abordagem suave, com formulário de registo para exceções, apenas em inglês, múltiplos avisos antes de bans temporários progressivos, terminando em ban permanente para abuso repetido.

Princípios de desenho:

- Desencorajar por desenho, não por vigilância pesada: créditos ligados à conta, itens de poder comprados com créditos ligados à conta/personagem, slots de personagem generosos, storage partilhado, recompensas por participação real e limites razoáveis a sessões simultâneas.
- Exceções legítimas por formulário em inglês: agregado familiar com IP partilhado, jogadores no mesmo alojamento, necessidades de acessibilidade, recuperação de conta e casos semelhantes. Pedir apenas os dados mínimos necessários.
- Escada de sanções proposta: aviso educativo, aviso formal, congelamento temporário de créditos, ban temporário curto, ban temporário mais longo, ban permanente. Cada passo com motivo registado e possibilidade de recurso pelo formulário em inglês.
- Punir abuso demonstrado — furar tetos, farm sincronizado, transferência sistemática para uma conta principal, bots ou RMT — e não a mera existência de contas no mesmo IP.

## Mercado e alt vending

Decisão de Allan: mecanismo próprio de Auction House substitui alt vending.

Desenho recomendado:

- Uma única montra por conta, acessível nas cidades principais, com vendas e ordens de compra enquanto o jogador está offline. Isto remove a necessidade de personagens Merchant paradas e de contas secundárias para vending.
- Limite de anúncios por conta, não por personagem; duração limitada dos anúncios; taxa de anúncio e imposto de venda em zeny como sink económico.
- Pesquisa por item, cartas/enchants, refinamento e preço; histórico recente de preços para reduzir scams e manipulação.
- Itens ligados à conta, incluindo poder comprado com créditos, não podem ser anunciados. Créditos não são negociáveis nem compráveis no mercado.
- Preservar identidade Merchant sem recriar alt vending: skills de Merchant podem reduzir taxas ou aumentar anúncios dentro de limites modestos, sem vantagem exclusiva de acesso ao mercado.
- Entrega por correio/storage da conta, com registo de transações para auditoria anti-RMT e anti-duplicação.
- Desvio consciente ao vanilla: Auction House é QoL moderno; deve ser apresentado como tal, não como fidelidade ao kRO.
- Estado técnico verificado em 2026-12-25: o rAthena escolhido traz o Auction System legacy oficial (backend, SQL e NPCs), mas desligado por omissão, com limites de 5 itens/bids por personagem, duração de 1–48 horas, taxa de 12.000 zeny/hora e preço máximo de 500M. O cliente Rust não tem janela de auction. É base reaproveitável de escrow/mail, não a Auction House moderna acima; é preciso UI própria e extensão do modelo para preço fixo, buy orders, montra por conta, stacks e histórico.

## Teleporter

Decisão de Allan em 2026-12-25: teleporter limitado, com desbloqueio.

- Cidades principais.
- Entradas de dungeon apenas; nunca interiores, pisos avançados ou salas de MVP.
- Fields comuns em lista curada de hubs de leveling muito usados ou remotos.
- Desbloqueio por descoberta na conta: a primeira viagem faz-se pelos meios normais; depois o destino fica disponível.
- Custo pequeno em zeny por distância/nível, com cidades baratas ou grátis para níveis baixos.
- Sem atalhos para castelos WoE, interiores de instâncias, mapas bloqueados por quest ou requisitos de acesso por cumprir.

## Decisões em aberto

1. O que compra o pagamento opcional: cosméticos/apoio, conveniência, créditos ou outra vantagem.
2. Créditos compram poder da antiga cash shop ou apenas cosméticos/conveniência.
3. Episódio/mecânica alvo e grau de proximidade ao kRO atual.
4. Rates e ritmo de progressão.
5. Cliente: oficial patched, rustnarok-client, ou ambos.
6. Teto semanal de créditos, catch-up e ponderação por dificuldade em créditos/hora esperados.
7. Língua do servidor e da comunidade; o formulário de exceções será apenas em inglês.
