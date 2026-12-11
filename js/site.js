/* =====================================================================
   Victorino Finanças · site de vendas
   ---------------------------------------------------------------------
   CONFIGURAÇÃO: troque aqui os links e os preços. É só isso que você
   precisa mexer. Link vazio ('') = o botão mostra "em breve".
   ===================================================================== */
const CONFIG = {
  links: {
    appStore: '', //   ex: 'https://apps.apple.com/br/app/...'
    googlePlay: 'https://play.google.com/store/apps/details?id=br.com.victorinoeng.financas&hl=pt_BR',
    webApp: 'https://victorinofinance.netlify.app/financa',
    whatsapp: '5527992692229', // só números, com DDI e DDD
    privacidade: 'https://victorinofinance.netlify.app/privacidade',
    termos: 'https://victorinofinance.netlify.app/termos',
    excluirConta: 'https://victorinofinance.netlify.app/excluir-conta',
  },
  // preço do plano ANUAL (o mesmo que está em Ajustes do painel)
  precos: {
    essencial: 319,
    completo: 399,
  },
};

(function () {
  'use strict';
  document.documentElement.classList.remove('sem-js');

  const brl = (v, casas) =>
    v.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL', minimumFractionDigits: casas, maximumFractionDigits: casas });

  // ------------------------------------------------------------ preços
  for (const [plano, valor] of Object.entries(CONFIG.precos)) {
    const ano = Number(valor) || 0;
    const inteiro = Number.isInteger(ano);
    document.querySelectorAll(`[data-preco="${plano}"]`).forEach((el) => (el.textContent = brl(ano, inteiro ? 0 : 2)));
    document.querySelectorAll(`[data-preco-mes="${plano}"]`).forEach((el) => (el.textContent = brl(ano / 12, 2)));
  }

  // ------------------------------------------------------------ aviso rápido
  const toast = document.getElementById('toast');
  let tempoToast;
  function avisar(texto) {
    toast.textContent = texto;
    toast.classList.add('mostrar');
    clearTimeout(tempoToast);
    tempoToast = setTimeout(() => toast.classList.remove('mostrar'), 3200);
  }

  // ------------------------------------------------------------ links
  const EM_BREVE = {
    appStore: 'Em breve na App Store. Enquanto isso, use pelo navegador!',
    googlePlay: 'Em breve no Google Play. Enquanto isso, use pelo navegador!',
    whatsapp: 'O WhatsApp de atendimento ainda não foi configurado.',
  };
  document.querySelectorAll('[data-link]').forEach((a) => {
    const chave = a.getAttribute('data-link');
    let url = CONFIG.links[chave] || '';
    if (chave === 'whatsapp' && url) {
      const numero = String(url).replace(/\D/g, '');
      const texto = a.getAttribute('data-whats-texto') || '';
      url = `https://wa.me/${numero}${texto ? `?text=${encodeURIComponent(texto)}` : ''}`;
    }
    if (url) {
      a.href = url;
      a.target = '_blank';
      a.rel = 'noopener noreferrer';
    } else {
      a.addEventListener('click', (e) => {
        e.preventDefault();
        avisar(EM_BREVE[chave] || 'Link ainda não configurado.');
      });
    }
  });

  // ------------------------------------------------------------ topo e menu
  const topo = document.getElementById('topo');
  const botao = document.getElementById('menuBotao');
  const aoRolar = () => topo.classList.toggle('rolou', window.scrollY > 20);
  aoRolar();
  window.addEventListener('scroll', aoRolar, { passive: true });

  function fecharMenu() {
    document.body.classList.remove('menu-aberto');
    botao.setAttribute('aria-expanded', 'false');
    botao.setAttribute('aria-label', 'Abrir o menu');
  }
  botao.addEventListener('click', () => {
    const aberto = document.body.classList.toggle('menu-aberto');
    botao.setAttribute('aria-expanded', String(aberto));
    botao.setAttribute('aria-label', aberto ? 'Fechar o menu' : 'Abrir o menu');
  });
  document.querySelectorAll('#menu a').forEach((a) => a.addEventListener('click', fecharMenu));
  document.addEventListener('keydown', (e) => e.key === 'Escape' && fecharMenu());
  document.addEventListener('click', (e) => {
    if (document.body.classList.contains('menu-aberto') && !e.target.closest('#menu, #menuBotao')) fecharMenu();
  });

  // ------------------------------------------------------------ aparecer ao rolar
  const itens = document.querySelectorAll('.revelar');
  if ('IntersectionObserver' in window && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const obs = new IntersectionObserver(
      (entradas) => {
        for (const e of entradas) {
          if (e.isIntersecting) {
            e.target.classList.add('visivel');
            obs.unobserve(e.target);
          }
        }
      },
      { rootMargin: '0px 0px -8% 0px', threshold: 0.08 },
    );
    itens.forEach((el) => obs.observe(el));
  } else {
    itens.forEach((el) => el.classList.add('visivel'));
  }

  // ------------------------------------------------------------ dúvidas: uma aberta por vez
  const faqs = document.querySelectorAll('.faq details');
  faqs.forEach((d) =>
    d.addEventListener('toggle', () => {
      if (d.open) faqs.forEach((o) => o !== d && (o.open = false));
    }),
  );

  // ------------------------------------------------------------ ano do rodapé
  const ano = document.getElementById('ano');
  if (ano) ano.textContent = String(new Date().getFullYear());
})();
