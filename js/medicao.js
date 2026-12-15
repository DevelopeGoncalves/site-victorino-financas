/* Victorino Finanças · eventos de medição (GA4 / Google Tag Manager)
   Só empurra eventos para window.dataLayer. Não cria conta nem ID de medição.
   Para ativar: instale o snippet do GTM (ou gtag) no <head> e crie no GTM gatilhos de
   "Evento personalizado" com estes nomes:
     vf_calculou · vf_compartilhou · vf_clicou_google_play · vf_clicou_testar_7_dias · vf_leu_artigo · vf_clique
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
          : 'vf_clique';
        enviar(ev, n);
        return;
      }
      var a = t && t.closest ? t.closest('a') : null;
      if (!a) return;
      if (a.getAttribute('data-link') === 'googlePlay' || /play\.google\.com/.test(a.getAttribute('href') || '')) enviar('vf_clicou_google_play', 'home');
      else if (a.getAttribute('href') === '#baixar' && /7 dias/i.test(a.textContent)) enviar('vf_clicou_testar_7_dias', 'home');
    } catch (err) { /* ignorado */ }
  }, true);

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
