"""Confere a leitura do perguntas.json pelo jogo e a área de administração.

Uso (com o jogo servido em http://localhost:8000):
    python3 testes/administracao.py

O que confere (ADR-019):
  - o jogo troca as perguntas de reserva pelas do perguntas.json;
  - sem o arquivo, ou com pergunta incompleta, fica com as de reserva;
  - perguntas que chegam durante a partida só entram na partida seguinte;
  - a administração abre sem erro, recusa pergunta incompleta, edita,
    cadastra e publica um perguntas.json no formato certo;
  - publicação recusada por conflito mostra o aviso.
A API do GitHub é simulada: nenhuma chave real é usada e nada é publicado.
"""
import sys, os, json, base64, re
from playwright.sync_api import sync_playwright

BASE = os.environ.get('JOGO_URL', 'http://localhost:8000/index.html').rsplit('/', 1)[0] + '/'
ARQ = os.path.join(os.path.dirname(__file__), '..', 'perguntas.json')
falhas = []


def confere(cond, msg):
    print(('ok    ' if cond else 'FALHA ') + msg)
    if not cond:
        falhas.append(msg)


def jogo(b, resposta):
    ctx = b.new_context(service_workers='block')
    p = ctx.new_page()
    erros = []
    p.on('pageerror', lambda e: erros.append(str(e)))
    p.route('**/perguntas.json', resposta)
    p.goto(BASE + 'index.html')
    p.wait_for_timeout(700)
    return ctx, p, erros


def comecar(p):
    p.evaluate("document.querySelector('[data-a=iniciar]').click()")
    p.evaluate("document.querySelector('[data-a=trat][data-v=a]').click()")
    p.evaluate("() => { const e = document.querySelector('#nome'); e.value = 'Teste'; e.dispatchEvent(new Event('input', {bubbles: true})); }")
    p.evaluate("document.querySelector('[data-a=exemplo][data-v=\"0\"]').click()")
    p.evaluate("document.querySelector('#fm').requestSubmit()")


dados = json.load(open(ARQ, encoding='utf-8'))
alterado = json.loads(json.dumps(dados))
alterado['etapas'][0]['perguntas'][0]['pergunta'] = 'PERGUNTA DO TESTE'
incompleto = json.loads(json.dumps(alterado))
incompleto['etapas'][1]['perguntas'][0]['fonte'] = ''
json_ok = lambda d: (lambda r: r.fulfill(status=200, content_type='application/json', body=json.dumps(d)))

with sync_playwright() as pw:
    b = pw.chromium.launch()

    # 1. jogo lê o arquivo
    ctx, p, erros = jogo(b, json_ok(alterado))
    confere(p.evaluate('Q.protocolo[0][0]') == 'PERGUNTA DO TESTE', 'o jogo usa as perguntas do perguntas.json')
    confere(p.evaluate('Q.protocolo.length') == len(alterado['etapas'][0]['perguntas']), 'quantidade de perguntas da etapa igual à do arquivo')
    confere(not erros, 'jogo sem erro de JavaScript com o arquivo')
    ctx.close()

    # 2. pergunta incompleta: a etapa fica com a reserva, as outras mudam
    ctx, p, erros = jogo(b, json_ok(incompleto))
    reserva = dados['etapas'][1]['perguntas'][0]['fonte']
    confere(p.evaluate('Q.procuradoria[0][6]') == reserva, 'etapa com pergunta incompleta fica com as perguntas de reserva')
    confere(p.evaluate('Q.protocolo[0][0]') == 'PERGUNTA DO TESTE', 'as outras etapas usam o arquivo')
    ctx.close()

    # 3. sem o arquivo
    ctx, p, erros = jogo(b, lambda r: r.fulfill(status=404, body=''))
    confere(p.evaluate('Q.protocolo[0][0]') == dados['etapas'][0]['perguntas'][0]['pergunta'], 'sem o arquivo, o jogo usa as perguntas de reserva')
    confere(not erros, 'jogo sem erro de JavaScript sem o arquivo')
    ctx.close()

    # 4. arquivo chega durante a partida
    pendente = {}
    ctx, p, erros = jogo(b, lambda r: pendente.setdefault('r', r))
    comecar(p)
    p.wait_for_timeout(200)
    pendente['r'].fulfill(status=200, content_type='application/json', body=json.dumps(alterado))
    p.wait_for_timeout(400)
    confere(p.evaluate('Q.protocolo[0][0]') != 'PERGUNTA DO TESTE', 'perguntas não mudam no meio da partida')
    p.evaluate('ACT.sair()')
    comecar(p)
    p.wait_for_timeout(200)
    confere(p.evaluate('Q.protocolo[0][0]') == 'PERGUNTA DO TESTE', 'perguntas novas entram na partida seguinte')
    ctx.close()

    # 5. administração com a API do GitHub simulada
    estado = {'sha': 'a1', 'conteudo': json.dumps(dados).encode(), 'puts': []}

    def api(route):
        req, url = route.request, route.request.url
        if req.method == 'PUT':
            corpo = json.loads(req.post_data)
            estado['puts'].append(corpo)
            if corpo.get('sha') != estado['sha']:
                return route.fulfill(status=409, body='{}')
            estado['conteudo'] = base64.b64decode(corpo['content'])
            estado['sha'] = 'b%d' % len(estado['puts'])
            return route.fulfill(status=200, content_type='application/json', body=json.dumps({'content': {'sha': estado['sha']}}))
        if '/contents/' in url:
            return route.fulfill(status=200, content_type='application/json', body=json.dumps({'sha': estado['sha'], 'content': base64.b64encode(estado['conteudo']).decode()}))
        if re.search(r'/repos/[^/]+/[^/]+$', url):
            return route.fulfill(status=200, content_type='application/json', body=json.dumps({'permissions': {'push': True}}))
        route.fulfill(status=404, body='{}')

    ctx = b.new_context()
    p = ctx.new_page()
    erros = []
    p.on('pageerror', lambda e: erros.append(str(e)))
    p.route('https://api.github.com/**', api)
    p.goto(BASE + 'admin.html')
    p.wait_for_timeout(800)
    confere(p.locator('.item').count() == len(dados['etapas'][0]['perguntas']), 'administração lista as perguntas da 1ª etapa')
    confere(p.locator('[data-a=publicar]').is_disabled(), 'sem alteração, Publicar fica desligado')
    p.click('[data-a=chave]')
    p.fill('#inChave', 'chave-de-teste')
    p.click('#fChave button[type=submit]')
    p.wait_for_timeout(800)
    # nova pergunta incompleta é recusada
    p.click('[data-a=nova]')
    p.fill('#c-pergunta', 'Pergunta nova do teste?')
    p.click('#form button[type=submit]')
    confere(p.locator('.campo.erro').count() > 0, 'pergunta incompleta não é salva')
    for campo, valor in [('certa', 'Certa'), ('texto0', 'Errada 1'), ('comentario0', 'Motivo 1'), ('texto1', 'Errada 2'), ('comentario1', 'Motivo 2'),
                         ('texto2', 'Errada 3'), ('comentario2', 'Motivo 3'), ('explicacao', 'Explicação'), ('fonte', 'RI, art. 1º')]:
        p.fill('#c-' + campo, valor)
    p.click('#form button[type=submit]')
    # altera a 1ª pergunta
    p.click('[data-a=editar][data-v="0"]')
    p.fill('#c-pergunta', 'Enunciado alterado pelo teste?')
    p.click('#form button[type=submit]')
    confere('2 alterações' in p.inner_text('#info'), 'barra mostra 2 alterações pendentes')
    p.click('[data-a=publicar]')
    p.click('#simC')
    p.wait_for_timeout(800)
    novo = json.loads(estado['conteudo'])
    ps = novo['etapas'][0]['perguntas']
    confere(novo['versao'] == dados['versao'] + 1, 'publicação aumenta a versão')
    confere(ps[0]['pergunta'] == 'Enunciado alterado pelo teste?' and ps[-1]['pergunta'] == 'Pergunta nova do teste?', 'arquivo publicado tem a pergunta alterada e a nova')
    confere('_id' not in json.dumps(novo) and '_orig' not in json.dumps(novo), 'arquivo publicado sem campos internos da página')
    confere(all(set(q) == {'pergunta', 'certa', 'erradas', 'explicacao', 'fonte'} for g in novo['etapas'] + novo['imprevistos'] for q in g['perguntas']), 'todas as perguntas no formato do jogo')
    # conflito
    estado['sha'] = 'outra-pessoa'
    p.click('[data-a=editar][data-v="1"]')
    p.fill('#c-fonte', 'RI, art. 2º')
    p.click('#form button[type=submit]')
    p.click('[data-a=publicar]')
    p.click('#simC')
    p.wait_for_timeout(600)
    confere('Outra pessoa publicou' in p.inner_text('#avisos'), 'conflito de publicação mostra o aviso')
    confere(p.evaluate('document.documentElement.scrollWidth') <= 1280, 'administração sem rolagem horizontal')
    confere(not erros, 'administração sem erro de JavaScript')
    ctx.close()
    b.close()

print('\n%d falha(s)' % len(falhas))
sys.exit(1 if falhas else 0)
