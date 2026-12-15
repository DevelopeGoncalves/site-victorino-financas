/* =====================================================================
   Victorino Finanças · site de vendas — contador de acessos e cliques
   ---------------------------------------------------------------------
   Conta (só números, sem cookie, sem nome, sem telefone, sem IP):
     · quantas pessoas entram no site, de onde vêm (Instagram, Google...);
     · até onde elas rolam (funcionalidades, planos, baixar...);
     · quem clica em App Store, Google Play, WhatsApp, nos planos e na calculadora.
   Os números aparecem na aba "Site App Victorino Finanças" da Gestão, e o
   clique em baixar o app avisa o seu celular.

   Como usar: copie este arquivo para a pasta js/ do site e coloque, no fim
   do index.html (junto do site.js):
       <script src="js/rastreio.js" defer></script>

   Para NÃO contar os seus próprios acessos neste aparelho, abra o site uma
   vez com  ?semrastreio=1  no endereço (e  ?semrastreio=0  para voltar a contar).
   Para testar sem sujar os números reais, abra com  ?rastreio=teste.
   ===================================================================== */
(function () {
  'use strict';
  try {
    // Destino(s) dos eventos. Para ligar o OUTRO sistema, defina ANTES deste script (ex.: em js/config-rastreio.js):
    //   window.VF_RASTREIO = { endpoints: ['https://seu-sistema/api/rastrear'] };
    // 'endpoints' recebe os eventos ALEM do padrao; para trocar o padrao use { endpoint: '...' }.
    // Formato do envio e lista de eventos: RASTREIO.md
    var CFG = window.VF_RASTREIO || {};
    var ENDPOINT = CFG.endpoint || 'https://melksngotmwkaydsvkgm.supabase.co/functions/v1/rastrear';
    var DESTINOS = [ENDPOINT].concat(Array.isArray(CFG.endpoints) ? CFG.endpoints : []);

    var busca = location.search || '';
    var modoTeste = /[?&]rastreio=teste(&|$)/.test(busca);

    // ---- este aparelho não conta (o dono do site) ---------------------------------------
    function lerLocal(k) {
      try { return localStorage.getItem(k); } catch (e) { return null; }
    }
    function gravarLocal(k, v) {
      try { localStorage.setItem(k, v); } catch (e) { /* navegador sem armazenamento */ }
    }
    var m = busca.match(/[?&]semrastreio=([01])(&|$)/);
    if (m) gravarLocal('vf_semrastreio', m[1]);
    if (lerLocal('vf_semrastreio') === '1') return;

    // ---- máquina de desenvolvimento não conta (a não ser no modo teste) -----------------
    var h = location.hostname;
    var local = h === 'localhost' || h === '127.0.0.1' || h === '::1' || /\.local$/.test(h) || /^(10|192\.168)\./.test(h);
    if (local && !modoTeste) return;

    // ---- código anônimo do visitante (fica só neste navegador) --------------------------
    function aleatorio(n) {
      var letras = 'abcdefghijklmnopqrstuvwxyz0123456789';
      var saida = '';
      try {
        var bytes = new Uint8Array(n);
        crypto.getRandomValues(bytes);
        for (var i = 0; i < n; i++) saida += letras[bytes[i] % letras.length];
      } catch (e) {
        for (var j = 0; j < n; j++) saida += letras[Math.floor(Math.random() * letras.length)];
      }
      return saida;
    }
    var visitante = modoTeste ? 'teste-' + aleatorio(16) : lerLocal('vf_v');
    if (!visitante || !/^[A-Za-z0-9_-]{8,40}$/.test(visitante)) {
      visitante = aleatorio(20);
      gravarLocal('vf_v', visitante);
    }

    // ---- de onde a pessoa veio ----------------------------------------------------------
    function origemDoAcesso() {
      var utm = busca.match(/[?&]utm_source=([^&]+)/);
      if (utm) return decodeURIComponent(utm[1]).toLowerCase().slice(0, 40);
      var ref = document.referrer;
      if (!ref) return '';
      var host = '';
      try { host = new URL(ref).hostname.replace(/^www\./, '').toLowerCase(); } catch (e) { return ''; }
      if (!host || host === location.hostname.replace(/^www\./, '')) return '';
      if (/instagram/.test(host)) return 'instagram';
      if (/facebook|(^|\.)fb\.|lm\.facebook/.test(host)) return 'facebook';
      if (/google\./.test(host)) return 'google';
      if (/bing\./.test(host)) return 'bing';
      if (/(^|\.)t\.co$|twitter|(^|\.)x\.com$/.test(host)) return 'x';
      if (/whatsapp|wa\.me/.test(host)) return 'whatsapp';
      if (/youtube|youtu\.be/.test(host)) return 'youtube';
      if (/tiktok/.test(host)) return 'tiktok';
      if (/linkedin|lnkd\.in/.test(host)) return 'linkedin';
      return host.slice(0, 60);
    }

    // ---- envio (não atrapalha a página nunca) -------------------------------------------
    function enviar(tipo, alvo) {
      try {
        var corpo = { v: visitante, t: tipo, p: location.pathname };
        if (alvo) corpo.a = alvo;
        if (tipo === 'visita') corpo.o = origemDoAcesso();
        try { document.dispatchEvent(new CustomEvent('vf:evento', { detail: corpo })); } catch (e) { /* ignorado */ }
        var texto = JSON.stringify(corpo);
        DESTINOS.forEach(function (url) {
          // text/plain: o navegador manda direto, sem pré-verificação; o sendBeacon sobrevive à troca de página
          if (navigator.sendBeacon && navigator.sendBeacon(url, new Blob([texto], { type: 'text/plain' }))) return;
          fetch(url, { method: 'POST', body: texto, headers: { 'Content-Type': 'text/plain' }, keepalive: true, mode: 'no-cors' }).catch(function () {});
        });
      } catch (e) { /* ignorado de propósito */ }
    }

    // API pública: window.vfRastrear('nome-do-clique') registra um clique pelo mesmo caminho
    window.vfRastrear = function (nome) { enviar('clique', String(nome).toLowerCase().replace(/[^a-z0-9_-]/g, '').slice(0, 40)); };

    // API publica: window.vfRastrear('nome-do-clique') registra um clique pelo mesmo caminho
    window.vfRastrear = function (nome) { enviar('clique', String(nome).toLowerCase().replace(/[^a-z0-9_-]/g, '').slice(0, 40)); };

    // ---- 1) visita (uma por sessão do navegador) ----------------------------------------
    var jaContou = false;
    try { jaContou = !!sessionStorage.getItem('vf_s'); sessionStorage.setItem('vf_s', '1'); } catch (e) { /* conta uma vez por carregamento */ }
    if (!jaContou) enviar('visita');

    // ---- 2) até onde a pessoa rolou -----------------------------------------------------
    var SECOES = ['inicio', 'funcionalidades', 'familia', 'como-funciona', 'planos', 'seguranca', 'duvidas', 'baixar'];
    var vistas = {};
    if ('IntersectionObserver' in window) {
      var obs = new IntersectionObserver(
        function (entradas) {
          entradas.forEach(function (e) {
            var id = e.target.id;
            if (e.isIntersecting && !vistas[id]) {
              vistas[id] = true;
              enviar('secao', id);
              obs.unobserve(e.target);
            }
          });
        },
        // "viu a seção" = ela cruzou a faixa do meio da tela
        { rootMargin: '-40% 0px -40% 0px', threshold: 0 }
      );
      SECOES.forEach(function (id) {
        var el = document.getElementById(id);
        if (el) obs.observe(el);
      });
    }

    // ---- 3) cliques ---------------------------------------------------------------------
    var LINKS = ['appStore', 'googlePlay', 'webApp', 'whatsapp', 'privacidade', 'termos', 'excluirConta'];
    document.addEventListener(
      'click',
      function (e) {
        try {
          // qualquer elemento com data-rastrear="nome" conta como clique com esse nome (ex.: calculadora)
          var r = e.target && e.target.closest ? e.target.closest('[data-rastrear]') : null;
          if (r) {
            var nomeR = String(r.getAttribute('data-rastrear')).toLowerCase().replace(/[^a-z0-9_-]/g, '').slice(0, 40);
            if (nomeR) enviar('clique', nomeR);
            return;
          }
          var a = e.target && e.target.closest ? e.target.closest('a') : null;
          if (!a) return;
          var link = a.getAttribute('data-link');
          if (link) {
            if (LINKS.indexOf(link) >= 0) enviar('clique', link);
            return;
          }
          if (a.getAttribute('href') === '#baixar') {
            var plano = a.closest('.plano');
            var preco = plano && plano.querySelector('[data-preco]');
            var nome = preco && preco.getAttribute('data-preco');
            enviar('clique', nome === 'essencial' || nome === 'completo' ? 'plano-' + nome : 'ir-para-baixar');
          }
        } catch (err) { /* ignorado de propósito */ }
      },
      true
    );

    // ---- 4) "estou aqui" (para o número de pessoas online agora) ------------------------
    // a cada 30 s com a página aberta e a pessoa ativa; para sozinho depois de 15 min parada
    var ultimaAcao = Date.now();
    ['scroll', 'click', 'keydown', 'touchstart', 'mousemove'].forEach(function (ev) {
      window.addEventListener(ev, function () { ultimaAcao = Date.now(); }, { passive: true });
    });
    setInterval(function () {
      if (document.visibilityState === 'visible' && Date.now() - ultimaAcao < 15 * 60 * 1000) enviar('ping');
    }, 30000);
  } catch (e) {
    /* o contador nunca pode quebrar o site */
  }
})();
