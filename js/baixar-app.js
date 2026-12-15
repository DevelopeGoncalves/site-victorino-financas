/* Victorino Finanças · funil de download do app (calculadoras e blog)
   - Detecta o aparelho (iPhone / Android / computador) e aponta cada botão "Baixar" para a loja certa.
   - Marca a origem do download (calculadora ou artigo) no link do Google Play (referrer/UTM).
   - Mostra uma barra fixa de download no celular depois que a pessoa começa a ler/usar.
   - Todo clique sai pelo mesmo mecanismo de rastreio (data-rastrear → js/rastreio.js, medicao.js
     e o evento "vf:evento", veja RASTREIO.md).
   Configure os links aqui. Link vazio = o iPhone cai no "usar pelo navegador". */
(function () {
  'use strict';
  var LINKS = {
    appStore: '', // ex.: 'https://apps.apple.com/br/app/...'  (vazio = ainda não publicado)
    googlePlay: 'https://play.google.com/store/apps/details?id=br.com.victorinoeng.financas&hl=pt_BR',
    webApp: 'https://victorinofinance.netlify.app/financa'
  };
  var ua = navigator.userAgent || '';
  var ios = /iPad|iPhone|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
  var android = /Android/i.test(ua);
  var os = ios ? 'ios' : android ? 'android' : 'desktop';

  var p = location.pathname.replace(/^\/|\/$/g, '');
  var tipo = /^blog(\/|$)/.test(p) ? 'blog' : /^calculadoras?$/.test(p) || p === '' ? 'hub' : 'calculadora';
  var slug = (p.split('/').pop() || 'home').slice(0, 60);

  function comOrigem(url, destino) {
    try {
      var u = new URL(url);
      var utm = 'utm_source=site&utm_medium=' + tipo + '&utm_campaign=' + encodeURIComponent(slug) + '&utm_content=' + destino;
      if (u.hostname === 'play.google.com') u.searchParams.set('referrer', utm);
      else if (u.hostname === 'apps.apple.com') { u.searchParams.set('ct', slug.slice(0, 40)); u.searchParams.set('mt', '8'); }
      else utm.split('&').forEach(function (kv) { var a = kv.split('='); u.searchParams.set(a[0], a[1]); });
      return u.toString();
    } catch (e) { return url; }
  }
  function destinoDoAparelho() {
    if (os === 'ios') return LINKS.appStore ? { url: comOrigem(LINKS.appStore, 'appstore'), nome: 'appstore', rotulo: 'Baixar na App Store' }
      : { url: comOrigem(LINKS.webApp, 'web'), nome: 'web', rotulo: 'Usar no iPhone (grátis 7 dias)' };
    return { url: comOrigem(LINKS.googlePlay, 'googleplay'), nome: 'googleplay', rotulo: 'Baixar na Google Play' };
  }
  var d = destinoDoAparelho();

  // 1) todos os botões que hoje apontam para a Google Play passam a apontar para a loja certa
  document.querySelectorAll('a[href*="play.google.com"]').forEach(function (a) {
    a.href = d.url;
    a.textContent = d.rotulo;
    var r = a.getAttribute('data-rastrear') || '';
    a.setAttribute('data-rastrear', r.replace(/-(googleplay|appstore|web)$/, '') + '-' + d.nome);
  });

  // 2) barra fixa só no celular
  if (os === 'desktop' || tipo === 'hub') return;
  try { if (sessionStorage.getItem('vf_barra_off')) return; } catch (e) {}
  var texto = tipo === 'blog' ? 'Coloque isso em prática: controle seus gastos no app' : 'Salve esse cálculo e acompanhe seu dinheiro no app';
  var barra = document.createElement('div');
  barra.className = 'barra-app';
  barra.setAttribute('role', 'complementary');
  barra.innerHTML = '<img src="/img/icone.png" width="40" height="40" alt=""><p><b>Victorino Finanças</b><span></span></p><a class="btn" rel="noopener"></a><button type="button" aria-label="Fechar">×</button>';
  barra.querySelector('span').textContent = texto;
  var bt = barra.querySelector('a');
  bt.href = d.url;
  bt.textContent = os === 'ios' && !LINKS.appStore ? 'Abrir' : 'Baixar';
  bt.setAttribute('data-rastrear', 'barra-' + tipo + '-' + d.nome);
  barra.querySelector('button').addEventListener('click', function () {
    barra.classList.remove('on');
    try { sessionStorage.setItem('vf_barra_off', '1'); } catch (e) {}
  });
  document.body.appendChild(barra);
  var mostrou = false;
  function aoRolar() {
    var alt = document.documentElement.scrollHeight - innerHeight;
    if (!mostrou && alt > 0 && scrollY / alt > 0.25) { mostrou = true; barra.classList.add('on'); removeEventListener('scroll', aoRolar); }
  }
  addEventListener('scroll', aoRolar, { passive: true });
  setTimeout(function () { if (!mostrou) { mostrou = true; barra.classList.add('on'); } }, 15000);
})();
