# ADR-022 — Painel do mandato com o Legis e faixa curta no celular

- **Status:** Aceito
- **Data:** 25/12/2026 (refeito em 27/12/2026)
- **Complementa:** ADR-020 (direção visual "Folha de processo")

## Contexto

O painel acima de cada pergunta usava barras de progresso genéricas e
contadores cinza alinhados à direita ("31 MESES", "casa 2 de 3"), que o
responsável pelo projeto considerou com "cara de IA". Além disso, no
celular (390 × 844, uns 700 px visíveis com as barras do navegador), a
última alternativa terminava em 761 px: o aluno precisava rolar para ver
as opções.

Foram mostradas prévias de 14 painéis (A a P) e três sugestões de uma
revisão independente. A escolha final foi feita por imagem, em 24 e
25/12/2026.

## Decisão

1. **Retrato do Legis como "foto do parlamentar"**, como no painel da
   sessão, com tarja **PRESENTE** (verde). Com 1 vida ou 12 meses ou menos
   a tarja vira **ATENÇÃO** (vermelha) e o Legis inclina a cabeça.
2. **Nome e ementa inteiros**, sem reticências.
3. **Cargo com os corações** na mesma linha; embaixo, **★ e o total**, com
   **uma bolinha por estrela até o próximo cargo** (douradas = conquistadas).
4. **Mandato em anos e meses** ("2 anos 7 meses") com os **quatro anos
   ("1º ano" a "4º ano")**: o tempo que resta fica forte, o gasto fica
   apagado e um tique marca hoje. Em vermelho no fim do mandato.
5. **Trilho das etapas** com a cabeça do Legis na etapa atual e o nome da
   etapa embaixo dela (só no celular; no computador continua o tabuleiro).
6. **Sem textos de contagem**: saíram "casa 2 de 3", "de 4 anos",
   "fim do mandato" e "faltam N para subir". Tudo continua por extenso para
   o leitor de tela (`.sr`).
7. **Faixa curta no celular**: durante a partida, o painel vira uma faixa
   de cerca de 68 px (foto pequena com tarja sem texto, corações, ★, tempo
   e trilho pequeno) e o botão **Painel** abre o painel completo
   (`aria-expanded`, sem redesenhar a tela, o foco fica no botão). As
   bolinhas ficam só no painel completo, porque não cabem em telas estreitas.
8. **Faixa da etapa mais baixa no celular** nas perguntas (104 → 60 px);
   a faixa grande da abertura de etapa (`.cena.gr`) fica igual.

## Consequências

- Celular 390 px: as quatro alternativas terminam em ~580 px na pergunta
  comum e ~680 px na casa de imprevisto (antes 761 e 875 px).
- Ainda não cabe sem rolar a casa de imprevisto que também mostra o aviso
  "Do gabinete de Legis" no fim do mandato (~800 px): fica para depois.
- No computador nada muda de lugar: painel completo e tabuleiro de 22 casas.
- O número de bolinhas varia com o cargo (10 a 14); em telas estreitas a
  fileira quebra de linha.
- As regras de CSS do painel antigo (`.hc`, `.md`, `.bx`, `.xv`) foram
  removidas.
