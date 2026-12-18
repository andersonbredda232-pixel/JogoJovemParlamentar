# ADR-019 — Perguntas em arquivo próprio e área de administração

- **Status:** Aceito
- **Data:** 18/12/2026
- **Substitui em parte:** ADR-001 (as perguntas saem do arquivo único) e
  ADR-003 (as perguntas deixam de ser editadas no código)

## Contexto

Anderson pediu um "perfil de administrador" para cadastrar e alterar as
perguntas sem depender de programador, mantendo o jogo igual para quem joga,
as mesmas cores e a mesma identidade visual, e o funcionamento como PWA.

Até a v32 as perguntas ficavam no `index.html`, nas listas `Q` e `EVENTOS`
(ADR-003). Editar exigia mexer no código: uma vírgula ou aspa errada deixava
a tela em branco.

O jogo é publicado no GitHub Pages, que só entrega arquivos e não executa
programa no servidor. O próprio GitHub, porém, tem uma API que grava
arquivos no repositório.

## Decisão

- **Arquivo `perguntas.json`:** guarda as perguntas das 7 etapas e dos 8
  imprevistos, com campos de nome claro (`pergunta`, `certa`, `erradas`
  com `texto` e `comentario`, `explicacao`, `fonte`), além de `versao` e
  `atualizado`.
- **Jogo (`index.html`):**
  - busca o `perguntas.json` ao abrir e troca as perguntas de reserva pelas
    do arquivo;
  - nunca troca no meio de uma partida: se o arquivo chegar durante o jogo,
    as perguntas novas entram na partida seguinte;
  - uma etapa ou um imprevisto com pergunta incompleta no arquivo fica com
    as perguntas de reserva;
  - se o arquivo faltar (por exemplo, jogo aberto com dois cliques, sem
    servidor), usa as listas `Q` e `EVENTOS` do código, que passam a ser só
    reserva;
  - `VETO` é recalculado com as perguntas novas e, se nenhuma pergunta da
    Prefeitura falar de veto, usa todas as da Prefeitura;
  - o motor e as regras não mudaram.
- **Área de administração (`admin.html`):**
  - mesma identidade visual do jogo (anil, Bebas Neue, Montserrat, botões
    em forma de tecla e ícones Phosphor);
  - lista as perguntas por etapa e por imprevisto, com busca;
  - formulário com um campo para cada parte da pergunta, contador de
    caracteres com limite recomendado e prévia que usa o próprio estilo do
    jogo (pergunta, acerto e o pop-up de cada errada);
  - não deixa salvar nem publicar pergunta incompleta (campo vazio ou
    alternativas repetidas) e avisa quando uma etapa fica com menos de 6
    perguntas;
  - as mudanças ficam como rascunho no navegador até o botão **Publicar no
    jogo**, que grava o `perguntas.json` no repositório pela API do GitHub;
  - **Histórico** lista as publicações e carrega uma versão anterior para
    publicar de novo (desfazer);
  - **Baixar arquivo** gera o `perguntas.json` para quem não tem a chave.
- **Chave de acesso:** a publicação exige um *fine-grained token* do GitHub,
  liberado só para este repositório e só para **Contents: Read and write**,
  guardado no navegador de quem administra. Sem a chave, a página abre e
  permite editar e baixar, mas não publica. O endereço `admin.html` não é
  divulgado no jogo, mas a proteção está na chave, não no segredo do
  endereço.
- **Conflito:** a publicação envia o `sha` do arquivo lido; se outra pessoa
  publicou antes, o GitHub recusa e a página orienta a baixar as alterações
  e recarregar.
- **PWA (`sw.js`, v33):**
  - o `perguntas.json` é buscado primeiro na internet e, sem internet, sai
    da cópia guardada;
  - o `admin.html` nunca passa pelo cache.

## Consequências

Positivas:

- quem não programa altera as perguntas por formulário, com conferência
  automática do formato de Crowder (ADR-004);
- cada publicação fica registrada no histórico do repositório e pode ser
  desfeita;
- o jogo continua instalável e funcionando sem internet;
- o resultado das partidas automáticas não mudou (mesmas perguntas, mesmo
  sorteio).

Negativas:

- as perguntas de reserva no `index.html` ficam desatualizadas em relação
  ao arquivo; só valem quando o arquivo não pode ser lido;
- a chave precisa ser criada no GitHub e renovada quando vencer;
- quem abre o jogo pela primeira vez sem internet depois de uma publicação
  vê as perguntas da última cópia guardada.

## Alternativas consideradas

- **Planilha do Google ou lista do SharePoint como fonte:** descartadas.
  A planilha não confere o formato das perguntas e depende de serviço
  externo; o SharePoint exige login, que os alunos não têm.
- **Script no servidor (PHP ou ASP.NET):** desnecessário no GitHub Pages.
  Fica como caminho se o jogo for para um servidor da Câmara: só a função
  `publicar()` do `admin.html` muda.
- **Editar o JSON à mão:** descartada por ser tão arriscada quanto editar o
  código.
