#!/usr/bin/env python3
"""Gera /privacidade.html, /termos.html e /excluir-conta.html a partir de ferramentas/legais/*.html
(texto oficial do app). Para mudar o texto, edite os arquivos de ferramentas/legais/ e rode este script."""
import os, re, html
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://victorinofinancas.com.br'
PLAY = 'https://play.google.com/store/apps/details?id=br.com.victorinoeng.financas&amp;hl=pt_BR'
PAGINAS = {
    'privacidade': ('Política de Privacidade | Victorino Finanças', 'Como o Victorino Finanças usa, protege e apaga seus dados, de acordo com a LGPD. Veja seus direitos e como falar com a gente.'),
    'termos': ('Termos de Uso | Victorino Finanças', 'Termos de uso do app Victorino Finanças: conta, teste grátis de 7 dias, plano anual, inteligência artificial e encerramento.'),
    'excluir-conta': ('Como excluir a conta | Victorino Finanças', 'Veja como excluir sua conta e todos os seus dados do Victorino Finanças, pelo app ou por e-mail, sem custo.'),
}
RODAPE = '<footer><div class="w"><p><b>Victorino Finanças</b> · Victorino Eng · Serra, ES</p><p><a href="/calculadoras/">Calculadoras</a> · <a href="/blog/">Blog</a> · <a href="/privacidade.html">Privacidade</a> · <a href="/termos.html">Termos de uso</a> · <a href="/excluir-conta.html">Excluir conta</a></p><p><a href="https://wa.me/5527992692229" rel="noopener" data-rastrear="rodape-whatsapp">WhatsApp (27) 99269-2229</a> · <a href="https://www.instagram.com/victorino.eng/" rel="noopener">Instagram @victorino.eng</a></p><p>© Victorino Finanças. Conteúdo educativo, não é recomendação de investimento. As simulações não garantem resultado.</p></div></footer>'
for k, (titulo, desc) in PAGINAS.items():
    corpo = open(os.path.join(RAIZ, 'ferramentas', 'legais', k + '.html'), encoding='utf-8').read()
    corpo = corpo.replace('class="legal-data"', 'class="mut"')
    corpo = corpo.replace('href="/excluir-conta"', 'href="/excluir-conta.html"').replace('href="/termos"', 'href="/termos.html"').replace('href="/privacidade"', 'href="/privacidade.html"')
    url = f'{SITE}/{k}.html'
    ld = '{"@context":"https://schema.org","@type":"WebPage","name":"%s","url":"%s","inLanguage":"pt-BR","publisher":{"@type":"Organization","name":"Victorino Finanças","url":"%s/"}}' % (titulo.split(' |')[0], url, SITE)
    h = f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#f5f8ee">
<meta name="color-scheme" content="light">
<link rel="icon" type="image/png" sizes="32x32" href="/img/favicon-32.png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="Victorino Finanças">
<meta property="og:title" content="{titulo}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/img/compartilhar.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{titulo}">
<meta name="twitter:description" content="{html.escape(desc)}">
<link rel="stylesheet" href="/css/calculadora.css?v=20261216">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<header class="top"><div class="w">
<a class="brand" href="/"><img src="/img/icone-64.webp" width="32" height="32" alt="Logo do app Victorino Finanças"><span>Victorino Finanças</span></a>
<nav class="topnav" aria-label="Principal"><a href="/calculadoras/">Calculadoras</a><a href="/blog/">Blog</a><a class="btn sec" href="{PLAY}" rel="noopener" data-rastrear="legal-googleplay">Baixar na Google Play</a></nav>
</div></header>
<main class="w">
<nav class="bc" aria-label="Você está em"><a href="/">Início</a> › {titulo.split(' |')[0]}</nav>
<article>
{corpo}
</article>
</main>
{RODAPE}
<script src="/js/rastreio.js" defer></script>
<script src="/js/medicao.js" defer></script>
</body>
</html>
'''
    open(os.path.join(RAIZ, k + '.html'), 'w', encoding='utf-8').write(h)
    print(k, len(titulo))
