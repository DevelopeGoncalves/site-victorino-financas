/* Victorino Finanças · eventos de medição (GA4 / Google Tag Manager)
   Só empurra eventos para window.dataLayer. Não cria conta nem ID de medição.
   Para ativar: instale o snippet do GTM (ou gtag) no <head> e crie no GTM gatilhos de
   "Evento personalizado" com estes nomes:
     vf_calculou · vf_compartilhou · vf_clicou_google_play · vf_clicou_testar_7_dias · vf_clicou_whatsapp · vf_leu_artigo · vf_clique
   Campos enviados: vf_alvo (nome do botão) e vf_pagina (caminho da página). */
(function () {
  'use strict';
  window.dataLayer = window.dataLayer || [];
  function enviar(evento, alvo) {
    try { window.dataLayer.push({ event: evento, vf_alvo: alvo || '', vf_pagina: location.pathname }); } catch (e) { /* ignorado */ }
  }
  document.addEventListener('click', function (e) {
    try {
      var t = e.target;
      var r = t && t.closest ? t.closest('[data-rastrear]') : null;
      if (r) {
        var n = r.getAttribute('data-rastrear') || '';
        var ev = /-calcular$/.test(n) ? 'vf_calculou'
          : /-compartilhar$/.test(n) ? 'vf_compartilhou'
          : /googleplay|-play$/.test(n) ? 'vf_clicou_google_play'
          : /whatsapp/.test(n) ? 'vf_clicou_whatsapp'
          : 'vf_clique';
        enviar(ev, n);
        return;
      }
      var a = t && t.closest ? t.closest('a') : null;
      if (!a) return;
      if (/wa\.me|api\.whatsapp/.test(a.href || '') || a.getAttribute('data-link') === 'whatsapp') enviar('vf_clicou_whatsapp', location.pathname);
      else if (a.getAttribute('data-link') === 'googlePlay' || /play\.google\.com/.test(a.getAttribute('href') || '')) enviar('vf_clicou_google_play', 'home');
      else if (a.getAttribute('href') === '#baixar' && /7 dias/i.test(a.textContent)) enviar('vf_clicou_testar_7_dias', 'home');
    } catch (err) { /* ignorado */ }
  }, true);

  /* guarda os UTMs do anúncio e repassa para a Google Play (referrer) e para o app no navegador */
  try {
    var CH = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term', 'gclid', 'fbclid'];
    var q = new URLSearchParams(location.search), achou = {};
    CH.forEach(function (k) { if (q.get(k)) achou[k] = q.get(k); });
    if (Object.keys(achou).length) sessionStorage.setItem('vf_utm', JSON.stringify(achou));
    var ut = JSON.parse(sessionStorage.getItem('vf_utm') || '{}');
    if (Object.keys(ut).length) {
      var cod = Object.keys(ut).map(function (k) { return k + '=' + encodeURIComponent(ut[k]); }).join('&');
      var aplicar = function () {
        document.querySelectorAll('a[href]').forEach(function (a) {
          try {
            var u = new URL(a.href);
            if (u.hostname === 'play.google.com' && u.pathname.indexOf('/store/apps') === 0) {
              if (u.searchParams.get('referrer') !== cod) { u.searchParams.set('referrer', cod); a.href = u.toString(); }
            } else if (u.hostname === 'app.victorinofinancas.com.br' || (u.hostname === 'victorinofinance.netlify.app' && u.pathname.indexOf('/financa') === 0)) {
              var mudou = false;
              Object.keys(ut).forEach(function (k) { if (u.searchParams.get(k) !== ut[k]) { u.searchParams.set(k, ut[k]); mudou = true; } });
              if (mudou) a.href = u.toString();
            }
          } catch (e2) { /* ignorado */ }
        });
      };
      aplicar();
      window.addEventListener('load', aplicar);
      document.addEventListener('click', aplicar, true);
    }
  } catch (e) { /* ignorado */ }

  /* leu o artigo até o fim (evento vf_leu_artigo) */
  try {
    if (/^\/blog\/[^/]+\/$/.test(location.pathname) && 'IntersectionObserver' in window) {
      var art = document.querySelector('article');
      if (art) {
        var fim = document.createElement('span');
        fim.setAttribute('aria-hidden', 'true');
        art.appendChild(fim);
        var io = new IntersectionObserver(function (es) {
          if (es[0].isIntersecting) { enviar('vf_leu_artigo', location.pathname); io.disconnect(); }
        });
        io.observe(fim);
      }
    }
  } catch (e) { /* ignorado */ }
})();
