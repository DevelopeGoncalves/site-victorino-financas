#!/usr/bin/env python3
"""Gera sitemap.xml a partir das páginas que existem no repositório.
lastmod = data em que o CONTEÚDO da página mudou pela última vez (guardado em ferramentas/lastmod.json)."""
import os, json, hashlib
from datetime import date
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://victorinofinancas.com.br'
IGNORAR = {'.git', '.github', 'ferramentas', 'css', 'js', 'img', 'previa', 'node_modules'}
arq_lm = os.path.join(RAIZ, 'ferramentas', 'lastmod.json')
lm = json.load(open(arq_lm)) if os.path.exists(arq_lm) else {}
paginas = []
for pasta, dirs, files in os.walk(RAIZ):
    dirs[:] = sorted(d for d in dirs if d not in IGNORAR)
    for f in sorted(files):
        if not f.endswith('.html') or f == '404.html':
            continue
        p = os.path.join(pasta, f)
        rel = os.path.relpath(p, RAIZ).replace(os.sep, '/')
        txt = open(p, encoding='utf-8').read()
        if 'name="robots" content="noindex' in txt:
            continue
        if rel == 'index.html': url = SITE + '/'
        elif f == 'index.html': url = SITE + '/' + rel[:-len('index.html')]
        else: url = SITE + '/' + rel
        paginas.append((url, rel, hashlib.sha1(txt.encode()).hexdigest()))
def peso(u):
    return (u.count('/'), u)
paginas.sort(key=lambda x: peso(x[0]))
saida = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
novo = {}
for url, rel, h in paginas:
    ant = lm.get(rel)
    d = ant['data'] if ant and ant['hash'] == h else date.today().isoformat()
    novo[rel] = {'hash': h, 'data': d}
    saida.append(f'  <url><loc>{url}</loc><lastmod>{d}</lastmod></url>')
saida.append('</urlset>')
open(os.path.join(RAIZ, 'sitemap.xml'), 'w', encoding='utf-8').write('\n'.join(saida) + '\n')
json.dump(novo, open(arq_lm, 'w'), indent=1, sort_keys=True)
print('sitemap:', len(paginas), 'páginas')
