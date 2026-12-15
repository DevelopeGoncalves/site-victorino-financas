#!/usr/bin/env python3
"""Victorino Finanças · gerador do blog (site estático, só Python padrão).

O que faz, a cada execução:
  1. lê ferramentas/blog/artigos/*.json
  2. artigos com "status": "publicado" viram páginas em /blog/<slug>/ (com SEO, GEO e JSON-LD)
  3. atualiza /blog/ (índice), /blog/categoria/*, /blog/busca.json, /blog/feed.xml,
     o bloco do blog no sitemap.xml e no llms.txt
  4. artigos com "status": "revisao" NÃO vão ao ar: só geram uma prévia em /blog/previa/<slug>/
     (noindex, bloqueada no robots.txt) quando você roda com --previa

REGRA DO PROJETO: artigo financeiro NUNCA é publicado sem revisão humana. O pipeline diário
só prepara (status "revisao", ou um Pull Request). Quem aprova é uma pessoa.
"""
import glob, html, json, os, re, shutil, sys, unicodedata
from datetime import date, datetime, timezone

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PASTA = os.path.dirname(os.path.abspath(__file__))
SITE = 'https://victorinofinancas.com.br'
PLAY = 'https://play.google.com/store/apps/details?id=br.com.victorinoeng.financas&hl=pt_BR'
CATEGORIAS = {
    'educacao-financeira': 'Educação financeira',
    'metodo-valor-livre': 'Método Valor Livre',
    'calculadoras-e-ferramentas': 'Calculadoras e ferramentas',
    'historias-de-quem-usa': 'Histórias de quem usa',
}
CALCULADORAS = {  # slug da página -> nome (para o "calculadora relacionada")
    'calculadora-juros-compostos': 'Calculadora de Juros Compostos',
    'calculadora-juros-simples': 'Calculadora de Juros Simples',
    'conversor-juros-anual-mensal': 'Conversor de Juros Anual em Mensal',
    'calculadora-quanto-guardar-por-mes': 'Quanto Guardar por Mês',
    'quanto-guardar-para-juntar-100-mil': 'Quanto Guardar para Juntar 100 Mil',
    'simulador-financiamento-tabela-price': 'Simulador de Financiamento Tabela Price',
    'simulador-financiamento-sac': 'Simulador de Financiamento SAC',
    'calculadora-de-porcentagem': 'Calculadora de Porcentagem',
    'calculadora-regra-de-tres': 'Calculadora de Regra de Três',
    'calculadora-alcool-ou-gasolina': 'Álcool ou Gasolina?',
    'calculadora-reserva-de-emergencia': 'Calculadora de Reserva de Emergência',
    'calculadora-salario-liquido': 'Calculadora de Salário Líquido',
}
PILAR = 'metodo-valor-livre-como-saber-quanto-voce-pode-gastar-hoje'
PROIBIDAS = ['rendimento garantido', 'rendimento garantido', 'garantimos', 'ganhe dinheiro fácil', 'enriqueça', 'lucro certo', 'sem risco', 'dinheiro fácil', 'fique rico']
MIN_PALAVRAS = 600


def esc(s):
    return html.escape(s, quote=True)


def slugify(t):
    t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode()
    t = re.sub(r'[^a-zA-Z0-9]+', '-', t).strip('-').lower()
    return t[:70].rstrip('-')


def texto_puro(h):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', h)).strip()


def carregar():
    arts = []
    for f in sorted(glob.glob(os.path.join(PASTA, 'artigos', '*.json'))):
        with open(f, encoding='utf-8') as fh:
            a = json.load(fh)
        a['_arquivo'] = f
        arts.append(a)
    return arts


def validar(a):
    """Devolve a lista de problemas. Lista vazia = pode publicar."""
    erros = []
    for campo in ['slug', 'title', 'h1', 'meta', 'categoria', 'data', 'resposta', 'corpo', 'faq', 'calculadora']:
        if not a.get(campo):
            erros.append(f'campo obrigatório vazio: {campo}')
    if erros:
        return erros
    if len(a['title']) > 60:
        erros.append(f'title com {len(a["title"])} caracteres (máximo 60)')
    if len(a['meta']) > 155:
        erros.append(f'meta description com {len(a["meta"])} caracteres (máximo 155)')
    if a['categoria'] not in CATEGORIAS:
        erros.append('categoria inválida: ' + a['categoria'])
    if a['calculadora'] not in CALCULADORAS:
        erros.append('calculadora inexistente: ' + a['calculadora'])
    if len(a['faq']) < 3:
        erros.append('FAQ precisa de pelo menos 3 perguntas')
    if re.search(r'<h1', a['corpo'] + a['resposta'], re.I):
        erros.append('o corpo não pode ter <h1> (o título já é o H1)')
    if a['corpo'].lower().count('<h2') < 3:
        erros.append('use pelo menos 3 subtítulos <h2>')
    palavras = len(texto_puro(a['resposta'] + ' ' + a['corpo'] + ' ' + ' '.join(q + ' ' + r for q, r in a['faq'])).split())
    if palavras < MIN_PALAVRAS:
        erros.append(f'só {palavras} palavras (mínimo {MIN_PALAVRAS})')
    tudo = texto_puro(a['resposta'] + a['corpo'] + a['meta'] + a['title']).lower()
    for p in PROIBIDAS:
        if p in tudo:
            erros.append(f'frase proibida (promessa de resultado): "{p}"')
    if re.search(r'SUBSTITUIR|TODO|XXX', a['corpo'] + a['resposta']):
        erros.append('há marcadores SUBSTITUIR/TODO no texto')
    if not re.search(r'\d', a['corpo']):
        erros.append('o artigo precisa de exemplo com números')
    return erros


# ------------------------------------------------------------------ páginas
ORG = {"@type": "Organization", "@id": SITE + "/#org", "name": "Victorino Finanças", "legalName": "Victorino Eng", "url": SITE + "/", "logo": SITE + "/img/icone.png"}


def cabeca(title, desc, caminho, ld, noindex=False, tipo='website'):
    url = SITE + caminho
    robots = '<meta name="robots" content="noindex, nofollow">\n' if noindex else ''
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{robots}<link rel="canonical" href="{url}">
<link rel="alternate" type="application/rss+xml" title="Blog Victorino Finanças" href="{SITE}/blog/feed.xml">
<meta name="theme-color" content="#f5f8ee">
<meta name="color-scheme" content="light">
<link rel="icon" type="image/png" sizes="32x32" href="/img/favicon-32.png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<meta property="og:type" content="{tipo}">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="Victorino Finanças">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/img/compartilhar.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{SITE}/img/compartilhar.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/css/calculadora.css?v=20261215">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=1)}
</script>
</head>
'''


def topo(pfx):
    return f'''<body>
<header class="top"><div class="w">
<a class="brand" href="/"><img src="/img/icone.png" width="32" height="32" alt="Logo do app Victorino Finanças"><span>Victorino Finanças</span></a>
<nav class="topnav" aria-label="Principal"><a href="/calculadoras/">Calculadoras</a><a href="/blog/">Blog</a><a class="btn sec" href="{PLAY}" rel="noopener" data-rastrear="{pfx}-googleplay">Baixar na Google Play</a></nav>
</div></header>
<main class="w">
'''


def rodape(extra_js=''):
    return f'''</main>
<footer><div class="w"><p><b>Victorino Finanças</b> · Victorino Eng · Serra, ES</p><p><a href="/calculadoras/">Calculadoras</a> · <a href="/blog/">Blog</a> · <a href="/privacidade.html">Privacidade</a> · <a href="/termos.html">Termos de uso</a> · <a href="/excluir-conta.html">Excluir conta</a></p><p><a href="https://wa.me/5527992692229" rel="noopener" data-rastrear="rodape-whatsapp">WhatsApp (27) 99269-2229</a> · <a href="https://www.instagram.com/victorino.eng/" rel="noopener">Instagram @victorino.eng</a></p><p>© Victorino Finanças. Conteúdo educativo, não é recomendação de investimento. As simulações não garantem resultado.</p></div></footer>
{extra_js}<script src="/js/baixar-app.js?v=20261215" defer></script>
<script src="/js/rastreio.js" defer></script>
<script src="/js/medicao.js" defer></script>
</body>
</html>
'''


def cta(pfx, titulo, texto):
    return f'''<section class="card cta">
<h2 style="margin-top:0">{titulo}</h2>
<p>{texto}</p>
<a class="btn" href="{PLAY}" rel="noopener" data-rastrear="{pfx}-googleplay">Baixar na Google Play</a>
</section>
'''


CTA_MEIO = ('Quanto posso gastar hoje?', 'No Victorino Finanças você lança um gasto em 2 toques ou por voz e o app mostra quanto você ainda pode gastar hoje, sem planilha. Teste 7 dias grátis, sem cartão.')
CTA_FIM = ('Coloque o Método Valor Livre em prática', 'O Victorino Finanças faz a conta do Valor Livre sozinho: você lança o gasto e vê quanto ainda pode gastar por dia. Teste 7 dias grátis, sem cartão.')


def data_br(iso):
    m = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro']
    d = datetime.strptime(iso, '%Y-%m-%d')
    return f'{d.day} de {m[d.month - 1]} de {d.year}'


def tempo_leitura(a):
    p = len(texto_puro(a['resposta'] + ' ' + a['corpo']).split())
    return max(1, round(p / 200))


def relacionados(a, publicados):
    outros = [x for x in publicados if x['slug'] != a['slug']]
    mesma = [x for x in outros if x['categoria'] == a['categoria']]
    resto = [x for x in outros if x['categoria'] != a['categoria']]
    # o artigo-pilar do método sempre entra se existir
    pilar = [x for x in outros if x['slug'] == PILAR]
    ordem = pilar + [x for x in mesma + resto if x not in pilar]
    return ordem[:3]


def pagina_artigo(a, publicados, previa=False):
    caminho = f'/blog/{"previa/" if previa else ""}{a["slug"]}/'
    canon = f'/blog/{a["slug"]}/'
    pub = a.get('data_publicacao') or a['data']
    mod = a.get('data_atualizacao') or pub
    calc_nome = CALCULADORAS[a['calculadora']]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "headline": a['h1'], "description": a['meta'], "inLanguage": "pt-BR", "datePublished": pub, "dateModified": mod,
         "author": {"@type": "Organization", "name": "Equipe Victorino Finanças", "url": SITE + "/"},
         "publisher": {"@id": SITE + "/#org"}, "image": SITE + "/img/compartilhar.jpg",
         "mainEntityOfPage": SITE + canon, "articleSection": CATEGORIAS[a['categoria']], "keywords": a.get('palavra_chave', '')},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in a['faq']]},
        ORG,
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Início", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Blog", "item": SITE + "/blog/"},
            {"@type": "ListItem", "position": 3, "name": a['h1'], "item": SITE + canon}]}]}
    h = cabeca(a['title'], a['meta'], canon, ld, noindex=previa, tipo='article')
    h = h.replace(f'<link rel="canonical" href="{SITE}{canon}">', f'<link rel="canonical" href="{SITE}{canon}">')
    h += topo('blog')
    cat = CATEGORIAS[a['categoria']]
    h += f'<nav class="bc" aria-label="Você está em"><a href="/">Início</a> › <a href="/blog/">Blog</a> › <a href="/blog/categoria/{a["categoria"]}/">{cat}</a></nav>\n'
    if previa:
        h += '<p class="card" style="border-color:#ff5d73"><strong>PRÉVIA, ainda não publicado.</strong> Esta página não aparece no Google. Para publicar: <code>python3 ferramentas/blog/publicar.py ' + a['slug'] + '</code></p>\n'
    h += f'<article class="post">\n<h1>{esc(a["h1"])}</h1>\n'
    h += f'<p class="post-meta">{cat} · <time datetime="{pub}">{data_br(pub)}</time> · {tempo_leitura(a)} min de leitura · Equipe Victorino Finanças</p>\n'
    h += f'<div class="resposta"><b>Resposta rápida</b>{a["resposta"]}</div>\n'
    # CTA no meio: depois do 2º <h2>
    partes = re.split(r'(?=<h2)', a['corpo'])
    meio = cta('blog-meio', *CTA_MEIO)
    if len(partes) >= 4:
        corpo = ''.join(partes[:3]) + meio + ''.join(partes[3:])
    else:
        corpo = a['corpo'] + meio
    h += corpo + '\n'
    h += f'<aside class="card"><b>Calculadora relacionada</b><p style="margin:.4em 0 0">Faça a simulação com os seus números: <a href="/{a["calculadora"]}/" data-rastrear="blog-calculadora">{calc_nome}</a>. Veja também <a href="/calculadoras/">todas as calculadoras</a>.</p></aside>\n'
    h += '<section aria-labelledby="h-faq"><h2 id="h-faq">Perguntas frequentes</h2>\n' + '\n'.join(f'<details><summary>{esc(q)}</summary><p>{r}</p></details>' for q, r in a['faq']) + '\n</section>\n'
    h += cta('blog-fim', *CTA_FIM)
    h += '</article>\n'
    rel = relacionados(a, publicados)
    h += '<section><h2>Leia também</h2><ul>'
    for r in rel:
        h += f'<li><a href="/blog/{r["slug"]}/">{esc(r["h1"])}</a></li>'
    h += f'<li><a href="/blog/">Todos os artigos do blog</a></li><li><a href="/">Conheça o app Victorino Finanças</a></li></ul></section>\n'
    h += rodape()
    return h


def cartao_post(a):
    pub = a.get('data_publicacao') or a['data']
    return f'<li class="pc"><a href="/blog/{a["slug"]}/" data-rastrear="blog-lista"><span class="pc-cat">{CATEGORIAS[a["categoria"]]}</span><b>{esc(a["h1"])}</b><small>{esc(a["meta"])}</small><span class="pc-data">{data_br(pub)}</span></a></li>'


DEPO = '''<!-- DEPOIMENTOS: seção oculta. Troque os marcadores por depoimentos REAIS e autorizados e apague "hidden". Nunca invente. -->
<section class="card" id="depoimentos" hidden>
<h2 style="margin-top:0">Quem usa, conta</h2>
<figure><blockquote>SUBSTITUIR POR DEPOIMENTO REAL (resultado concreto).</blockquote><figcaption><b>SUBSTITUIR: Nome</b> · SUBSTITUIR: Cidade</figcaption></figure>
</section>
'''

BUSCA_JS = '''<script>
(function(){var q=document.getElementById('busca'),ul=document.getElementById('posts'),n=document.getElementById('nenhum');if(!q)return;var dados=null;
function norm(s){return s.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'')}
function filtra(){var t=norm(q.value.trim());var itens=ul.querySelectorAll('li.pc');var achou=0;
for(var i=0;i<itens.length;i++){var ok=!t||norm(itens[i].textContent).indexOf(t)>-1;itens[i].hidden=!ok;if(ok)achou++}
n.hidden=achou>0}
q.addEventListener('input',filtra)})();
</script>
'''


def pagina_indice(publicados, categoria=None):
    if categoria:
        nome = CATEGORIAS[categoria]
        caminho = f'/blog/categoria/{categoria}/'
        title = f'{nome}: artigos | Blog Victorino Finanças'
        if len(title) > 60:
            title = f'{nome} | Blog Victorino Finanças'
        desc = f'Artigos de {nome.lower()} do blog do Victorino Finanças: finanças pessoais em português simples, com exemplos e contas.'
        lista = [a for a in publicados if a['categoria'] == categoria]
        h1 = nome
    else:
        caminho = '/blog/'
        title = 'Blog de Educação Financeira | Victorino Finanças'
        desc = 'Educação financeira em português simples: como saber quanto pode gastar hoje, sair do vermelho, montar reserva e organizar o mês.'
        lista = publicados
        h1 = 'Blog de Educação Financeira'
    desc = desc[:155]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Blog" if not categoria else "CollectionPage", "name": h1, "url": SITE + caminho, "inLanguage": "pt-BR", "publisher": {"@id": SITE + "/#org"},
         **({"blogPost": [{"@type": "BlogPosting", "headline": a['h1'], "url": f'{SITE}/blog/{a["slug"]}/', "datePublished": a.get('data_publicacao') or a['data']} for a in lista]} if lista else {})},
        ORG,
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Início", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Blog", "item": SITE + "/blog/"}] + ([{"@type": "ListItem", "position": 3, "name": nome, "item": SITE + caminho}] if categoria else [])}]}
    vazio = not publicados
    h = cabeca(title, desc, caminho, ld, noindex=vazio)
    h += topo('blog')
    h += f'<nav class="bc" aria-label="Você está em"><a href="/">Início</a> › ' + (f'<a href="/blog/">Blog</a> › {h1}' if categoria else 'Blog') + '</nav>\n'
    h += f'<h1>{h1}</h1>\n<p class="lead">Finanças pessoais em português simples, com exemplos e contas conferidas. Aqui você aprende o <a href="/blog/{PILAR}/">Método Valor Livre</a>: saber quanto pode gastar hoje, sem planilha.</p>\n'
    h += '<p class="chips"><a class="chip' + ('' if categoria else ' on') + '" href="/blog/">Todos</a>' + ''.join(f'<a class="chip{" on" if categoria == k else ""}" href="/blog/categoria/{k}/">{v}</a>' for k, v in CATEGORIAS.items() if any(a['categoria'] == k for a in publicados)) + '</p>\n'
    h += '<p><label class="sr" for="busca">Buscar no blog</label><input id="busca" type="search" placeholder="Buscar no blog (ex.: reserva, cartão, MEI)" autocomplete="off"></p>\n'
    if lista:
        h += '<ul class="posts" id="posts">\n' + '\n'.join(cartao_post(a) for a in lista) + '\n</ul>\n'
    else:
        h += '<ul class="posts" id="posts"></ul>\n<p class="card">Os primeiros artigos estão chegando. Enquanto isso, use as <a href="/calculadoras/">calculadoras gratuitas</a>.</p>\n'
    h += '<p id="nenhum" hidden>Nenhum artigo encontrado para essa busca.</p>\n'
    h += cta('blog', 'Quanto você pode gastar hoje?', 'No Victorino Finanças você lança um gasto em 2 toques ou por voz e vê quanto ainda pode gastar por dia, sem planilha. Teste 7 dias grátis, sem cartão.')
    h += DEPO
    h += '<section><h2>Calculadoras gratuitas</h2><ul>' + ''.join(f'<li><a href="/{s}/">{n}</a></li>' for s, n in list(CALCULADORAS.items())[:6]) + '</ul><p><a href="/calculadoras/">Ver todas as calculadoras</a> · <a href="/blog/feed.xml">RSS</a></p></section>\n'
    h += rodape(BUSCA_JS)
    return h


def escreve(caminho_rel, conteudo):
    destino = os.path.join(RAIZ, caminho_rel)
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    with open(destino, 'w', encoding='utf-8') as f:
        f.write(conteudo)


def rss(publicados):
    itens = ''
    for a in publicados[:30]:
        pub = a.get('data_publicacao') or a['data']
        d = datetime.strptime(pub, '%Y-%m-%d').replace(tzinfo=timezone.utc).strftime('%a, %d %b %Y 08:00:00 +0000')
        itens += f'<item><title>{html.escape(a["h1"])}</title><link>{SITE}/blog/{a["slug"]}/</link><guid>{SITE}/blog/{a["slug"]}/</guid><pubDate>{d}</pubDate><category>{CATEGORIAS[a["categoria"]]}</category><description>{html.escape(a["meta"])}</description></item>\n'
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>Blog Victorino Finanças</title><link>{SITE}/blog/</link><description>Educação financeira em português simples e o Método Valor Livre.</description><language>pt-BR</language>\n{itens}</channel></rss>\n'


def atualiza_sitemap(publicados):
    p = os.path.join(RAIZ, 'sitemap.xml')
    s = open(p, encoding='utf-8').read()
    s = re.sub(r'  <url><loc>' + re.escape(SITE) + r'/blog/[^<]*</loc>.*?</url>\n', '', s)
    novas = f'  <url><loc>{SITE}/blog/</loc><lastmod>{date.today().isoformat()}</lastmod></url>\n' if publicados else ''
    for k in CATEGORIAS:
        if any(a['categoria'] == k for a in publicados):
            novas += f'  <url><loc>{SITE}/blog/categoria/{k}/</loc><lastmod>{date.today().isoformat()}</lastmod></url>\n'
    for a in publicados:
        novas += f'  <url><loc>{SITE}/blog/{a["slug"]}/</loc><lastmod>{a.get("data_atualizacao") or a.get("data_publicacao") or a["data"]}</lastmod></url>\n'
    s = s.replace('</urlset>', novas + '</urlset>')
    open(p, 'w', encoding='utf-8').write(s)


def atualiza_llms(publicados):
    p = os.path.join(RAIZ, 'llms.txt')
    s = open(p, encoding='utf-8').read()
    s = re.sub(r'\n## Artigos do blog\n.*?(?=\n## |\Z)', '', s, flags=re.S).rstrip('\n') + '\n'
    if publicados:
        s += '\n## Artigos do blog\n' + ''.join(f'- [{a["h1"]}]({SITE}/blog/{a["slug"]}/): {a["meta"]}\n' for a in publicados[:40])
    open(p, 'w', encoding='utf-8').write(s)


def atualiza_robots():
    p = os.path.join(RAIZ, 'robots.txt')
    s = open(p, encoding='utf-8').read()
    if '/blog/previa/' not in s:
        s = s.replace('User-agent: *\nAllow: /\n', 'User-agent: *\nAllow: /\nDisallow: /blog/previa/\nDisallow: /ferramentas/\n', 1)
    open(p, 'w', encoding='utf-8').write(s)


def construir(previa=False):
    arts = carregar()
    publicados = sorted([a for a in arts if a.get('status') == 'publicado'], key=lambda x: (x.get('data_publicacao') or x['data']), reverse=True)
    for a in publicados:
        e = validar(a)
        if e:
            print(f'ERRO em {a["slug"]}:', *e, sep='\n  - ')
            sys.exit(1)
    # limpa o que o blog gera (menos prévia, tratada abaixo)
    for k in os.listdir(os.path.join(RAIZ, 'blog')) if os.path.isdir(os.path.join(RAIZ, 'blog')) else []:
        c = os.path.join(RAIZ, 'blog', k)
        if os.path.isdir(c) and k not in ('previa', 'categoria'):
            shutil.rmtree(c)
    shutil.rmtree(os.path.join(RAIZ, 'blog', 'categoria'), ignore_errors=True)
    shutil.rmtree(os.path.join(RAIZ, 'blog', 'previa'), ignore_errors=True)
    for a in publicados:
        escreve(f'blog/{a["slug"]}/index.html', pagina_artigo(a, publicados))
    escreve('blog/index.html', pagina_indice(publicados))
    for k in CATEGORIAS:
        if any(a['categoria'] == k for a in publicados):
            escreve(f'blog/categoria/{k}/index.html', pagina_indice(publicados, k))
    escreve('blog/busca.json', json.dumps([{"slug": a['slug'], "titulo": a['h1'], "resumo": a['meta'], "categoria": CATEGORIAS[a['categoria']]} for a in publicados], ensure_ascii=False))
    escreve('blog/feed.xml', rss(publicados))
    if previa:
        for a in arts:
            if a.get('status') == 'revisao':
                escreve(f'blog/previa/{a["slug"]}/index.html', pagina_artigo(a, publicados, previa=True))
    atualiza_sitemap(publicados)
    atualiza_llms(publicados)
    atualiza_robots()
    rev = [a['slug'] for a in arts if a.get('status') == 'revisao']
    print(f'blog: {len(publicados)} publicado(s), {len(rev)} em revisão' + (' (prévias geradas em /blog/previa/)' if previa and rev else ''))
    for s in rev:
        print('  em revisão:', s)


if __name__ == '__main__':
    construir(previa='--previa' in sys.argv)

# mantém os redirecionamentos (o build limpa as pastas do blog)
import subprocess as _sp
_sp.run([sys.executable, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'redirecionar.py')], check=True)
