# ADR-020 — Direção visual “Folha de processo”: cédula, carimbo e papel timbrado

- **Status:** Aceito
- **Data:** 24/12/2026 (refeito em 27/12/2026)
- **Substitui:** ADR-013 (botões como “teclas de votação”)
- **Complementa:** ADR-006 (identidade visual) e ADR-011 (acabamento)

## Contexto

Uma revisão de design (24/12/2026) apontou no jogo marcas de interface feita
por IA genérica: pílulas, botões com “tecla”, balões arredondados, cantos de
14 px em tudo, focos de cores diferentes e etiquetas coloridas de efeito.
Anderson pediu um visual profissional, ligado ao mundo da Câmara, e aprovou
por imagem as mudanças abaixo (só a tela inicial manteve o título como era).

## Decisão

O jogo se apresenta como os papéis de um processo legislativo:

1. **Papel e raio único:** cartões, botões e caixas com raio de 4 px
   (`--raio`). Exceção: o título e a foto da tela inicial (`--raio-titulo`,
   14 px), que Anderson preferiu manter.
2. **Botões planos:** principal em anil cheio, secundário com borda anil,
   sem “tecla”; links sublinhados (inclusive “Início” e “Consultar a
   Procuradoria”, com a lâmpada). Foco único, anil.
3. **Alternativas como cédula:** uma caixa só, uma linha por alternativa,
   letra num quadrado em Bebas Neue. Errada: fundo vermelho claro e texto
   riscado; certa: fundo verde claro e letra em verde.
4. **Enunciado direto no papel**, em negrito, e uma linha acima dele com o
   tipo da casa e o assunto da etapa (“Pergunta · Parecer jurídico”). Na
   faixa da etapa, durante a partida, só o nome da etapa.
5. **Bilhete do gabinete do Legis** (“Do gabinete de Legis”, com filete anil)
   no lugar do balão de fala. Na pergunta comum não há bilhete.
6. **Carimbos** nos vereditos: DEFERIDO no acerto, INDEFERIDO no pop-up de
   erro, a palavra do órgão no despacho da etapa, SANCIONADA/PROMULGADA e
   ARQUIVADO na tela final.
7. **Imprevisto** num quadro branco com filete amarelo à esquerda.
8. **Efeitos em texto** colorido (+3 estrelas, −1 vida), sem pílulas.
9. **Gabinete como protocolo:** cabeçalho “Câmara Municipal de Campinas ·
   Protocolo” na ficha do mandato.
10. **Etapa concluída como despacho:** quem assina (tabela `DESPACHO` no
    CONTEÚDO), o texto do que aconteceu, “Encaminhe-se à etapa seguinte” e o
    carimbo.
11. **Tela final:** na vitória, a lei publicada no “Diário Oficial” do jogo
    (com a indicação “Jogo Jovem Parlamentar”), com número fictício
    16.+número do PL; na derrota, o despacho de arquivamento com o motivo.
    Números em Bebas Neue. “Para rever” mostra onde foi o erro, a pergunta,
    cada alternativa marcada com o comentário dela, a certa, a explicação e
    a fonte.

## Consequências

- As cores novas ficam no bloco CORES (`--verde-ok`, `--verde-claro`,
  `--vermelho-claro`, `--vermelho-txt`, `--verm-txt`, `--amarelo-aviso`).
- A prévia da administração usa a mesma marcação (cédula, bilhete e
  carimbos).
- **Para a equipe pedagógica conferir:** os órgãos e palavras da tabela
  `DESPACHO` e o número fictício da lei.

## Alternativas descartadas

- Título da tela inicial em Bebas Neue sem a caixa anil: Anderson preferiu o
  título como era.
