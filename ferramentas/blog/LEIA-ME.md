# Blog do Victorino Finanças: como funciona o dia a dia

## Regra de ouro
**Artigo financeiro nunca vai ao ar sem uma pessoa ler.** O sistema prepara; um humano aprova (2 minutos).
Motivo: número errado em conteúdo de dinheiro prejudica o leitor, e o Google pune conteúdo automático de baixa qualidade.

## Peças
- `pautas.json`: fila de 60 pautas (15/12/2026 a 12/02/2027). Cada pauta tem palavra-chave, intenção de busca, calculadora para linkar e status (`fila` → `rascunho` → `publicado`).
- `artigos/<slug>.json`: o conteúdo de cada artigo (`status`: `revisao` ou `publicado`).
- `build.py`: gera as páginas, o índice, as categorias, o RSS, a busca, o sitemap e o llms.txt. Barra artigos que falham nas regras de qualidade.
- `gerar.py`: escreve o artigo da próxima pauta com a API da Anthropic (precisa de `ANTHROPIC_API_KEY`).
- `publicar.py`: aprova e publica um artigo em revisão.
- `depoimentos/<slug>.txt`: depoimento REAL para as pautas de sábado "História real". Sem o arquivo, a pauta é pulada.

## Fluxo diário (automático, com aprovação)
1. Todo dia às 08:00 (Brasília) o GitHub Actions (`.github/workflows/blog-diario.yml`) gera o artigo da próxima pauta e abre um **Pull Request**.
2. Você abre o PR, lê o **Deploy Preview**, confere números e afirmações.
3. Se estiver bom: **Merge**. Isso publica o artigo (a página, o índice, o sitemap e o RSS já vêm no PR).
4. No Google Search Console, peça a indexação da URL nova. Use a legenda de Instagram que vem no JSON (`instagram`).
Se algo estiver errado: comente no PR, edite o JSON ou feche o PR. Nada foi ao ar.

## Fluxo manual (sem GitHub Actions)
```
python3 ferramentas/blog/gerar.py --proxima            # cria rascunho + prévia em /blog/previa/<slug>/
python3 ferramentas/blog/publicar.py --listar          # o que está esperando aprovação
python3 ferramentas/blog/publicar.py <slug>            # APROVA e publica
```
(ou peça ao Claude: "aprova o artigo <slug>")

## Calendário editorial
Seg a sex: educação financeira ou Método Valor Livre. Sábado: bastidor do app ou história real. Domingo: guia prático com calculadora.

## Regras de qualidade (o `build.py` confere o que dá para conferir)
título até 60 caracteres · descrição até 155 · mínimo de 600 palavras · 3 ou mais `<h2>` · FAQ com 3 ou mais perguntas · exemplo com números · calculadora relacionada · sem promessa de rendimento ("garantido", "sem risco"...) · sem marcadores SUBSTITUIR.
Não dá para conferir sozinho (por isso a revisão humana): se as contas estão certas, se as afirmações sobre o app são reais, se o texto ajuda de verdade.
