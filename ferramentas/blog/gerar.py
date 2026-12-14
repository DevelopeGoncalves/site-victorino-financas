#!/usr/bin/env python3
"""Gera o artigo do dia a partir da fila de pautas (pautas.json), usando a API da Anthropic.

O artigo NUNCA vai ao ar sozinho:
  - modo padrão:  --status revisao   -> salva em artigos/<slug>.json e gera só a PRÉVIA (/blog/previa/)
  - modo Pull Request (GitHub Actions): --status publicado -> o artigo entra na página, mas só chega
    ao site quando uma pessoa faz o MERGE do Pull Request. Aprovar o PR = aprovar o artigo.

Uso:
  ANTHROPIC_API_KEY=... python3 ferramentas/blog/gerar.py --proxima
  python3 ferramentas/blog/gerar.py --id 7 --dry-run        (só mostra o prompt)
  python3 ferramentas/blog/gerar.py --de-json rascunho.json  (importa um artigo já escrito)

Pautas do tipo "historia" exigem um depoimento REAL em ferramentas/blog/depoimentos/<slug>.txt.
Sem esse arquivo a pauta é pulada: o sistema não inventa histórias de usuários.
"""
import argparse, json, os, re, sys, urllib.request, urllib.error
from datetime import date

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import build

MODELO = os.environ.get('BLOG_MODELO', 'claude-sonnet-5-5')

REGRAS = """Você é redator(a) de educação financeira do Victorino Finanças, um app brasileiro de controle financeiro pessoal.
Escreva em português do Brasil, simples, direto e acolhedor, para quem NÃO entende de finanças.

REGRAS INEGOCIÁVEIS
1. Números sempre conferidos e com a conta mostrada (ex.: "R$ 4.500 − R$ 2.300 − R$ 450 = R$ 1.750"). Se usar taxas, valores ou exemplos hipotéticos, diga que são ilustrativos. Não invente estatísticas, pesquisas, leis, valores de tabelas oficiais nem dados de usuários.
2. NUNCA prometa rendimento, ganho ou resultado financeiro. Não recomende produto financeiro específico. Diga "simulação" quando for o caso.
3. NUNCA invente funcionalidade do app. Funcionalidades reais: lançar gasto em 2 toques ou por voz; Valor Livre / Gestor Diário (quanto você pode gastar hoje); contas fixas e calendário; cartões e faturas; metas; família com login separado; importar extrato OFX; assistente com IA. Teste de 7 dias grátis, sem cartão. Android pela Google Play; iPhone pelo navegador por enquanto (App Store em breve).
4. Ensine o MÉTODO VALOR LIVRE: Valor Livre = (renda do mês − contas fixas − valor a guardar − gastos variáveis já feitos) ÷ dias restantes. O app é a ferramenta que faz essa conta sozinha. Feche o artigo mostrando como aplicar o método e mencionando o teste de 7 dias grátis sem cartão (o botão de download é inserido pelo site, não escreva URL da loja).
5. Responda a pergunta de busca logo nos 2 primeiros parágrafos (campo "resposta"), de forma citável por IA: direta, com um exemplo numérico curto.
6. Não use as palavras "garantido", "fácil", "enriquecer", "sem risco".

FORMATO DE SAÍDA: responda SOMENTE com um objeto JSON válido (sem markdown, sem cercas ```), com as chaves:
"title" (até 60 caracteres, com a palavra-chave), "h1", "meta" (até 155 caracteres, com a palavra-chave e o benefício),
"resposta" (HTML: 2 parágrafos <p>, o 1º com a resposta direta),
"corpo" (HTML com <h2>/<h3>, <p>, <ul>/<ol>/<li>, <strong>, <em>, <a>; mínimo 4 <h2>; 700 a 1000 palavras; exemplo com números; sem <h1>),
"faq" (lista de 4 a 5 pares [pergunta, resposta curta e factual de 2 a 4 frases]),
"instagram" (legenda de Instagram de até 400 caracteres, com 3 hashtags, reaproveitando o tema).
No corpo, inclua: 1 link para a calculadora indicada (<a href="/SLUG-DA-CALCULADORA/">texto</a>) e 1 link para o artigo pilar (<a href="/blog/PILAR/">Método Valor Livre</a>), quando fizer sentido.
"""


def carregar_pautas():
    return json.load(open(os.path.join(AQUI, 'pautas.json'), encoding='utf-8'))


def salvar_pautas(p):
    json.dump(p, open(os.path.join(AQUI, 'pautas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def depoimento(p):
    f = os.path.join(AQUI, 'depoimentos', p['slug'] + '.txt')
    return open(f, encoding='utf-8').read().strip() if os.path.exists(f) else None


def escolher(pautas, id_):
    for p in pautas:
        if id_ is not None:
            if p['id'] == id_:
                return p
        elif p['status'] == 'fila':
            if p['tipo'] == 'historia' and not depoimento(p):
                print(f'pulando pauta {p["id"]} (história real sem depoimento em depoimentos/{p["slug"]}.txt)')
                continue
            return p
    return None


def prompt_usuario(p, erros=None):
    s = REGRAS.replace('PILAR', build.PILAR)
    extra = ''
    if p['tipo'] == 'historia':
        extra = '\nESTA É UMA HISTÓRIA REAL. Use APENAS os fatos do depoimento abaixo, sem acrescentar nada:\n"""\n' + depoimento(p) + '\n"""\n'
    u = f"""{s}
PAUTA DE HOJE
- Título de trabalho: {p['titulo']}
- Palavra-chave alvo: {p['palavra_chave']}
- Intenção de busca: {p['intencao']}
- Tipo: {p['tipo']} (dia da semana: {p['dia']})
- Calculadora para linkar: /{p['calculadora']}/ ({build.CALCULADORAS[p['calculadora']]})
- Categoria: {build.CATEGORIAS[p['categoria']]}
{extra}"""
    if erros:
        u += '\nA tentativa anterior falhou nestas regras, corrija:\n- ' + '\n- '.join(erros)
    return u


def chamar_api(texto):
    chave = os.environ.get('ANTHROPIC_API_KEY')
    if not chave:
        print('Defina ANTHROPIC_API_KEY (no GitHub: Settings > Secrets > Actions).'); sys.exit(2)
    corpo = json.dumps({'model': MODELO, 'max_tokens': 8000, 'messages': [{'role': 'user', 'content': texto}]}).encode()
    req = urllib.request.Request('https://api.anthropic.com/v1/messages', data=corpo, headers={'x-api-key': chave, 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=300))
    except urllib.error.HTTPError as e:
        print('Erro da API:', e.code, e.read().decode()[:500]); sys.exit(2)
    t = ''.join(b.get('text', '') for b in r.get('content', []))
    i, j = t.find('{'), t.rfind('}')
    return json.loads(t[i:j + 1])


def montar(p, bruto, status):
    return dict(slug=p['slug'], title=bruto['title'], h1=bruto['h1'], meta=bruto['meta'], categoria=p['categoria'], palavra_chave=p['palavra_chave'],
                data=p['data_prevista'], calculadora=p['calculadora'], resposta=bruto['resposta'], corpo=bruto['corpo'], faq=bruto['faq'],
                instagram=bruto.get('instagram', ''), status=status)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--proxima', action='store_true')
    ap.add_argument('--id', type=int)
    ap.add_argument('--status', choices=['revisao', 'publicado'], default='revisao')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--de-json')
    a = ap.parse_args()
    pautas = carregar_pautas()
    p = escolher(pautas, a.id)
    if not p:
        print('Nenhuma pauta disponível na fila.'); sys.exit(0)
    print(f'Pauta {p["id"]} ({p["data_prevista"]}): {p["titulo"]}')
    if a.dry_run:
        print(prompt_usuario(p)); return
    if a.de_json:
        bruto = json.load(open(a.de_json, encoding='utf-8'))
    else:
        erros, bruto = None, None
        for tentativa in range(2):
            bruto = chamar_api(prompt_usuario(p, erros))
            art = montar(p, bruto, a.status)
            erros = build.validar(art)
            if not erros:
                break
            print('tentativa', tentativa + 1, 'reprovada:', *erros, sep='\n  - ')
        if erros:
            print('Não foi possível gerar um artigo dentro das regras. Nada foi salvo.'); sys.exit(1)
    art = montar(p, bruto, a.status)
    if a.status == 'publicado':
        art['data_publicacao'] = date.today().isoformat()
    erros = build.validar(art)
    if erros:
        print('Reprovado:', *erros, sep='\n  - '); sys.exit(1)
    os.makedirs(os.path.join(AQUI, 'artigos'), exist_ok=True)
    json.dump(art, open(os.path.join(AQUI, 'artigos', p['slug'] + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for q in pautas:
        if q['id'] == p['id']:
            q['status'] = 'publicado' if a.status == 'publicado' else 'rascunho'
    salvar_pautas(pautas)
    build.construir(previa=True)
    print('Artigo salvo como', a.status, '->', p['slug'])


if __name__ == '__main__':
    main()
