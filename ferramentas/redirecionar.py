#!/usr/bin/env python3
"""Cria páginas de redirecionamento (GitHub Pages não tem arquivo _redirects).
Mantém vivas URLs antigas/alternativas e as páginas legais. Rodado também pelo build do blog."""
import os
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://victorinofinancas.com.br'
LEGAL = 'https://victorinofinance.netlify.app'
MAPA = {
    'privacidade.html': LEGAL + '/privacidade',
    'termos.html': LEGAL + '/termos',
    'excluir-conta.html': LEGAL + '/excluir-conta',
    'calculadora-porcentagem/index.html': SITE + '/calculadora-de-porcentagem/',
    'blog/como-sair-do-vermelho/index.html': SITE + '/blog/como-sair-do-vermelho-passo-a-passo-para-organizar-as-dividas/',
    'blog/valor-livre-o-que-e/index.html': SITE + '/blog/metodo-valor-livre-como-saber-quanto-voce-pode-gastar-hoje/',
    'blog/quanto-guardar-para-reserva-de-emergencia/index.html': SITE + '/blog/reserva-de-emergencia-quanto-guardar-e-por-onde-comecar/',
}
for arq, dest in MAPA.items():
    p = os.path.join(RAIZ, arq)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(f'''<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><title>Redirecionando… | Victorino Finanças</title>
<meta name="robots" content="noindex"><link rel="canonical" href="{dest}">
<meta http-equiv="refresh" content="0; url={dest}"><meta name="viewport" content="width=device-width, initial-scale=1"></head>
<body><p>Redirecionando… <a href="{dest}">Clique aqui se não for automático.</a></p><script>location.replace({dest!r});</script></body></html>
''')
print(len(MAPA), 'redirecionamentos')
