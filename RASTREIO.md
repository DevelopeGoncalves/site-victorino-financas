# Rastreio de downloads e cliques: como ligar no outro sistema

O site já registra tudo por `js/rastreio.js` (sem cookie, sem dados pessoais). Há 3 formas de ligar o seu sistema, sem mexer nas páginas.

## 1) Receber os mesmos eventos por HTTP (recomendado)
Crie `js/config-rastreio.js` com o endereço do seu sistema e carregue-o ANTES do `rastreio.js`:
```js
window.VF_RASTREIO = { endpoints: ['https://SEU-SISTEMA/api/rastrear'] };
```
- `endpoints`: recebe os eventos além do destino atual (Supabase).
- `endpoint`: troca o destino padrão.
Cada evento chega como `POST` (`Content-Type: text/plain`, corpo JSON):
`{ "v": "id-anonimo-do-visitante", "t": "visita|secao|clique|ping", "p": "/caminho", "a": "alvo", "o": "origem" }`
(`o` só vem em `visita`: instagram, google, whatsapp... ou `utm_source`). O endpoint precisa aceitar CORS/`no-cors` e ler o corpo como texto.

## 2) Ouvir no navegador
```js
document.addEventListener('vf:evento', e => console.log(e.detail)); // mesmo JSON acima
window.vfRastrear('meu-botao');                                    // registra um clique manual
```

## 3) Google Tag Manager / GA4
`js/medicao.js` já empurra `vf_calculou`, `vf_compartilhou`, `vf_clicou_google_play`, `vf_leu_artigo`, `vf_clique` no `dataLayer`. Falta só instalar o GTM.

## Eventos de download e clique (`t = "clique"`, campo `a`)
Padrão do nome: `<onde>-<pagina>-<destino>`.
| Nome | Quando |
|---|---|
| `calc-<calculadora>-googleplay` / `-web` | botão Baixar no topo e nos blocos da calculadora (Android / iPhone sem App Store) |
| `calc-<calculadora>-appstore` | idem, quando `appStore` estiver preenchido |
| `calc-<calculadora>-calcular` / `-compartilhar` | usou ou compartilhou o cálculo |
| `blog-meio-…`, `blog-fim-…`, `blog-…` | CTAs do artigo |
| `barra-calculadora-…`, `barra-blog-…` | barra fixa de download no celular |
| `rodape-whatsapp` | WhatsApp do rodapé |
Os links de loja levam a origem: Google Play `referrer=utm_source=site&utm_medium=<blog|calculadora>&utm_campaign=<pagina>`; App Store `ct=<pagina>`.

## App Store
Ainda não publicado: deixe `appStore` vazio em `js/baixar-app.js` e em `js/site.js`. iPhone é levado a "Usar no iPhone" (versão web). Ao publicar, preencha o link nos dois arquivos e rode `python ferramentas/gerar_calculadoras.py` (use `PYTHONUTF8=1` no Windows).

## Testar sem sujar os números
Abra qualquer página com `?rastreio=teste`. Para o seu aparelho não contar: `?semrastreio=1`.
