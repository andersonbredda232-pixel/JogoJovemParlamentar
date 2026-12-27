# ADR-021 — Correções de robustez, acessibilidade e segurança (revisão da v33)

- **Status:** Aceito
- **Data:** 24/12/2026 (refeito em 27/12/2026)
- **Complementa:** ADR-002 (PWA), ADR-010 (acessibilidade), ADR-014
  (privacidade) e ADR-019 (perguntas em arquivo e administração)

## Contexto

A revisão da v33 (código, segurança, acessibilidade e usabilidade, em
24/12/2026) confirmou falhas que o jogador ou o administrador podem
encontrar: toque duplo respondendo a pergunta seguinte sem leitura; aviso
“Sair da partida?” que não era um diálogo; foco perdido no `body` a cada
clique; “Apagar meus dados” deixando “Vereadora” marcada; veto repetindo
pergunta já respondida na Prefeitura; service worker podendo guardar cópia
antiga; administração inserindo textos da API sem `esc()` e guardando a
chave para sempre; pasta antiga `jovem_parlamentar_pwa/` (v18) ainda
publicada; `perguntas.json` sem limites.

## Decisão

- **Toque duplo:** o porteiro dos cliques ignora o segundo toque de um
  clique duplo e qualquer toque até 350 ms depois de redesenhar. Cliques
  feitos por programa (testes) não passam pela trava.
- **“Sair da partida?”** é um diálogo (`role="dialog"`, `aria-modal`), com o
  foco em “Continuar jogando”, Tab preso nos dois botões, Esc para continuar
  e o fundo inerte (`inert`). Com o pop-up de erro aberto, o fundo também
  fica inerte.
- **Foco e anúncio:** `focoDaTela()` nunca deixa o foco no `body`; numa
  situação nova vai para o título ou o enunciado, e a região `#anuncio`
  resume o que mudou (`anuncioDaTela()`).
- **Alternativas** lidas com a letra e o estado (“errada, já tentada”,
  “resposta certa”, “descartada pela Procuradoria”).
- **Efeitos** dizem quanto resta: “−1 vida (restam 2)”. Com 6 meses ou menos
  (`AVISO_MESES`), o Legis avisa que o mandato está no fim.
- **Apagar meus dados** limpa também o tratamento escolhido.
- **Veto** não repete pergunta já respondida na Prefeitura.
- **Para rever** guarda 7 campos por erro: enunciado, certa, fonte,
  marcadas, explicação, etapa e comentários das marcadas.
- **Caderneta `jv1`** conferida na leitura (só inteiros e nome curto).
- **`perguntas.json`:** até 1 MB, 200 perguntas por grupo e 1.000 caracteres
  por texto (`LIMITE`); acima disso ficam as perguntas de reserva.
- **Service worker (v34):** instalação com `cache: 'reload'`;
  `perguntas.json` pela rede com prazo de 3 s antes da cópia guardada.
- **Administração:** `esc()` em versão, mensagens de erro e códigos; chave
  só nesta janela (`sessionStorage`), com a opção “Lembrar a chave neste
  computador”; aviso quando outra aba guarda um rascunho; a prévia lê o
  estilo do jogo pelo HTML (a busca de texto pegava o comentário do topo).
- **Pasta `jovem_parlamentar_pwa/`** removida.

## Consequências

- As 12 partidas de `testes/partidas.py` continuam iguais às da v33.
- Ficam para depois: Content-Security-Policy, imagens em arquivos separados,
  regra contra force-push no GitHub, aviso ao usar o Voltar do navegador.
