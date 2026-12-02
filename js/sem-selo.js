// Oculta o selo "Powered by Netlify" injetado pela plataforma.
(function () {
  var st = document.createElement('style');
  st.textContent = '[class*="netlify" i],[id*="netlify" i],a[href*="netlify.com"][style*="fixed"]{display:none!important}';
  document.head.appendChild(st);

  function limpa() {
    Array.prototype.slice.call(document.body.children).forEach(function (el) {
      if (el.tagName === 'SCRIPT' || el.tagName === 'STYLE') return;
      var txt = (el.shadowRoot ? el.shadowRoot.textContent : '') + (el.textContent || '');
      var pos = getComputedStyle(el).position;
      if (/powered by netlify/i.test(txt) && (pos === 'fixed' || el.shadowRoot || el.children.length < 5)) {
        el.style.setProperty('display', 'none', 'important');
      }
    });
  }
  new MutationObserver(limpa).observe(document.documentElement, { childList: true, subtree: true });
  document.addEventListener('DOMContentLoaded', limpa);
  window.addEventListener('load', function () { limpa(); setTimeout(limpa, 1500); });
})();
