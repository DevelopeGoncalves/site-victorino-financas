#!/usr/bin/env python3
"""APROVAR e PUBLICAR um artigo que está em revisão.

Uso:   python3 ferramentas/blog/publicar.py <slug-do-artigo>
       python3 ferramentas/blog/publicar.py --listar      (mostra os artigos em revisão)

Esta é a etapa HUMANA do pipeline: só rode depois de ler o artigo (a prévia fica em
/blog/previa/<slug>/) e conferir os números e as afirmações. O script ainda barra o que falha nas
regras de qualidade (título, descrição, FAQ, tamanho, promessas de resultado, marcadores).
"""
import json, os, sys
from datetime import date

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import build


def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    if sys.argv[1] == '--listar':
        for a in build.carregar():
            if a.get('status') == 'revisao':
                print(f'{a["data"]}  {a["slug"]}')
        return
    slug = sys.argv[1]
    arq = os.path.join(AQUI, 'artigos', slug + '.json')
    if not os.path.exists(arq):
        print('artigo não encontrado:', slug); sys.exit(1)
    a = json.load(open(arq, encoding='utf-8'))
    erros = build.validar(a)
    if erros:
        print('NÃO publicado. Corrija:', *erros, sep='\n  - '); sys.exit(1)
    a['status'] = 'publicado'
    a['data_publicacao'] = date.today().isoformat()
    json.dump(a, open(arq, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    pf = os.path.join(AQUI, 'pautas.json')
    pautas = json.load(open(pf, encoding='utf-8'))
    for p in pautas:
        if p['slug'] == slug:
            p['status'] = 'publicado'
    json.dump(pautas, open(pf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    build.construir(previa=True)
    print(f'\nPUBLICADO: https://victorinofinancas.com.br/blog/{slug}/')
    print('\nLegenda sugerida para o Instagram:\n' + a.get('instagram', '(sem legenda)'))
    print('\nPróximos passos: envie as alterações ao GitHub (main) e, no Search Console, peça a indexação desta URL.')


if __name__ == '__main__':
    main()
