/* Victorino Finanças · motor das calculadoras (uma página por cálculo).
   A página diz qual cálculo usar em <body data-calc="...">. JavaScript puro, sem bibliotecas. */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var brl = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' });
  var dec = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 2 });
  var dec4 = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 4 });
  var pct = function (x) { return dec.format(x) + '%'; };
  var pct4 = function (x) { return dec4.format(x) + '%'; };
  function n(id) {
    var el = $(id);
    if (!el || String(el.value).trim() === '') return NaN;
    var v = parseFloat(String(el.value).replace(',', '.'));
    return isFinite(v) ? v : NaN;
  }
  function bad() { for (var k = 0; k < arguments.length; k++) if (!isFinite(arguments[k])) return true; return false; }

  var CALC = {};

  CALC['juros-simples'] = function () {
    var c = n('capital'), t = n('taxa'), p = n('prazo');
    var tu = $('taxaUn').value, pu = $('prazoUn').value;
    if (bad(c, t, p) || c < 0 || t < 0 || p <= 0) return null;
    var im = (tu === 'ano' ? t / 12 : t) / 100;
    var meses = pu === 'ano' ? p * 12 : p;
    var j = c * im * meses, m = c + j, comp = c * Math.pow(1 + im, meses);
    return {
      big: ['Montante final', brl.format(m)],
      items: [['Capital inicial', brl.format(c)], ['Juros do período', brl.format(j)], ['Prazo considerado', dec.format(meses) + ' meses'], ['Taxa mensal usada', pct4(im * 100)], ['Para comparar: montante com juros compostos', brl.format(comp)]],
      share: 'Simulei juros simples: ' + brl.format(c) + ' a ' + pct4(im * 100) + ' ao mês por ' + dec.format(meses) + ' meses rendem ' + brl.format(j) + ' (total ' + brl.format(m) + ').'
    };
  };

  var MODOS = [
    ['Quanto é X% de Y?', 'X (%)', 'Y (valor)'],
    ['X é quantos % de Y?', 'X (valor)', 'Y (valor total)'],
    ['Aumento de X% sobre Y', 'X (% de aumento)', 'Y (valor inicial)'],
    ['Desconto de X% sobre Y', 'X (% de desconto)', 'Y (valor inicial)'],
    ['Variação percentual de A para B', 'A (valor inicial)', 'B (valor final)']
  ];
  CALC['porcentagem'] = function () {
    var m = parseInt($('modo').value, 10), a = n('a'), b = n('b');
    if (bad(a, b)) return null;
    var r;
    if (m === 0) { r = a / 100 * b; return { big: [a + '% de ' + dec.format(b), dec.format(r)], items: [['Cálculo', a + ' ÷ 100 × ' + dec.format(b)]], share: a + '% de ' + dec.format(b) + ' é ' + dec.format(r) + '.' }; }
    if (m === 1) { if (b === 0) return null; r = a / b * 100; return { big: [dec.format(a) + ' é quantos % de ' + dec.format(b), pct(r)], items: [['Cálculo', dec.format(a) + ' ÷ ' + dec.format(b) + ' × 100']], share: dec.format(a) + ' é ' + pct(r) + ' de ' + dec.format(b) + '.' }; }
    if (m === 2) { r = b * (1 + a / 100); return { big: ['Valor com aumento', dec.format(r)], items: [['Acréscimo', dec.format(r - b)], ['Valor inicial', dec.format(b)]], share: dec.format(b) + ' com aumento de ' + a + '% vira ' + dec.format(r) + '.' }; }
    if (m === 3) { r = b * (1 - a / 100); return { big: ['Valor com desconto', dec.format(r)], items: [['Desconto', dec.format(b - r)], ['Valor inicial', dec.format(b)]], share: dec.format(b) + ' com desconto de ' + a + '% fica ' + dec.format(r) + '.' }; }
    if (a === 0) return null;
    r = (b - a) / a * 100;
    return { big: [r >= 0 ? 'Aumento de' : 'Redução de', pct(Math.abs(r))], items: [['De', dec.format(a)], ['Para', dec.format(b)], ['Diferença', dec.format(b - a)]], share: 'De ' + dec.format(a) + ' para ' + dec.format(b) + ' a variação é de ' + pct(r) + '.' };
  };

  CALC['regra-de-tres'] = function () {
    var a = n('a'), b = n('b'), c = n('c'), inv = $('tipo').value === 'inversa';
    if (bad(a, b, c) || a === 0 || (inv && c === 0)) return null;
    var x = inv ? a * b / c : b * c / a;
    return {
      big: ['Valor de X', dec.format(x)],
      items: [['Tipo', inv ? 'Regra de três inversa' : 'Regra de três direta'], ['Cálculo', inv ? dec.format(a) + ' × ' + dec.format(b) + ' ÷ ' + dec.format(c) : dec.format(b) + ' × ' + dec.format(c) + ' ÷ ' + dec.format(a)]],
      share: 'Regra de três: se ' + dec.format(a) + ' corresponde a ' + dec.format(b) + ', então ' + dec.format(c) + ' corresponde a ' + dec.format(x) + (inv ? ' (inversa).' : '.')
    };
  };

  CALC['taxa-equivalente'] = function () {
    var t = n('taxa'), aMes = $('modo').value === 'anual';
    if (bad(t)) return null;
    var r = aMes ? (Math.pow(1 + t / 100, 1 / 12) - 1) * 100 : (Math.pow(1 + t / 100, 12) - 1) * 100;
    return {
      big: [aMes ? 'Taxa mensal equivalente' : 'Taxa anual equivalente', pct4(r)],
      items: [['Taxa informada', pct4(t) + (aMes ? ' ao ano' : ' ao mês')], ['Fórmula', aMes ? '(1 + taxa anual)^(1/12) − 1' : '(1 + taxa mensal)^12 − 1'], [aMes ? 'Para comparar: taxa proporcional (anual ÷ 12)' : 'Para comparar: taxa proporcional (mensal × 12)', pct4(aMes ? t / 12 : t * 12)]],
      share: pct4(t) + (aMes ? ' ao ano equivale a ' : ' ao mês equivale a ') + pct4(r) + (aMes ? ' ao mês.' : ' ao ano.')
    };
  };

  function financiamento(sac) {
    var pv = n('valor'), i = n('taxa') / 100, np = Math.round(n('prazo'));
    if (bad(pv, i, np) || pv <= 0 || i < 0 || np < 1 || np > 600) return null;
    var rows = [], saldo = pv, total = 0, par, am, j, first, last;
    var pmt = i === 0 ? pv / np : pv * i / (1 - Math.pow(1 + i, -np));
    for (var k = 1; k <= np; k++) {
      j = saldo * i;
      if (sac) { am = pv / np; par = am + j; } else { par = pmt; am = par - j; }
      saldo = Math.max(saldo - am, 0);
      total += par;
      if (k === 1) first = par;
      last = par;
      rows.push([String(k), brl.format(par), brl.format(j), brl.format(am), brl.format(saldo)]);
    }
    var items = sac
      ? [['Última parcela', brl.format(last)], ['Amortização mensal fixa', brl.format(pv / np)]]
      : [['Número de parcelas', String(np)]];
    items.push(['Total de juros', brl.format(total - pv)], ['Total pago', brl.format(total)], ['Valor financiado', brl.format(pv)]);
    return {
      big: [sac ? 'Primeira parcela' : 'Valor da parcela', brl.format(first)],
      items: items,
      table: { head: ['Mês', 'Parcela', 'Juros', 'Amortização', 'Saldo devedor'], rows: rows },
      share: 'Simulei um financiamento ' + (sac ? 'SAC' : 'Price') + ' de ' + brl.format(pv) + ' em ' + np + ' meses a ' + pct4(i * 100) + ' ao mês: ' + (sac ? 'primeira parcela de ' : 'parcela de ') + brl.format(first) + ' e total de juros de ' + brl.format(total - pv) + ' (simulação).'
    };
  }
  CALC['price'] = function () { return financiamento(false); };
  CALC['sac'] = function () { return financiamento(true); };

  CALC['quanto-guardar'] = function () {
    var meta = n('meta'), ini = n('inicial'), taxa = n('taxa'), anos = n('anos');
    if (isNaN(ini)) ini = 0;
    if (bad(meta, taxa, anos) || meta <= 0 || taxa < 0 || anos <= 0 || ini < 0) return null;
    var meses = Math.round(anos * 12), i = Math.pow(1 + taxa / 100, 1 / 12) - 1;
    var g = Math.pow(1 + i, meses);
    var fator = i === 0 ? meses : (g - 1) / i * (1 + i);
    var pmt = (meta - ini * g) / fator;
    if (pmt < 0) pmt = 0;
    var guardado = ini + pmt * meses;
    return {
      big: ['Guardar por mês', brl.format(pmt)],
      items: [['Meta', brl.format(meta)], ['Prazo', meses + ' meses'], ['Total que sai do seu bolso', brl.format(guardado)], ['Rendimento dos juros (simulado)', brl.format(Math.max(meta - guardado, 0))]],
      share: 'Para juntar ' + brl.format(meta) + ' em ' + dec.format(anos) + ' anos a ' + pct(taxa) + ' ao ano (simulação), preciso guardar ' + brl.format(pmt) + ' por mês.'
    };
  };

  CALC['alcool-gasolina'] = function () {
    var al = n('alcool'), ga = n('gasolina');
    if (bad(al, ga) || al <= 0 || ga <= 0) return null;
    var r = al / ga * 100, vale = r <= 70;
    var items = [['Preço do álcool ÷ gasolina', pct(r)], ['Regra dos 70%', vale ? 'Álcool até 70% da gasolina: compensa' : 'Álcool acima de 70% da gasolina: não compensa']];
    var ka = n('kmAlcool'), kg = n('kmGasolina');
    if (!bad(ka, kg) && ka > 0 && kg > 0) { items.push(['Custo por km com álcool', brl.format(al / ka)], ['Custo por km com gasolina', brl.format(ga / kg)]); }
    return {
      big: ['Abasteça com', vale ? 'Álcool' : 'Gasolina'],
      items: items,
      share: 'Álcool a ' + brl.format(al) + ' e gasolina a ' + brl.format(ga) + ': o álcool custa ' + pct(r) + ' da gasolina, então compensa abastecer com ' + (vale ? 'álcool.' : 'gasolina.')
    };
  };

  CALC['reserva'] = function () {
    var g = n('gastos'), m = n('meses'), j = n('guardado'), ap = n('aporte');
    if (isNaN(j)) j = 0;
    if (bad(g, m) || g <= 0 || m <= 0 || j < 0) return null;
    var meta = g * m, falta = Math.max(meta - j, 0);
    var items = [['Gastos mensais essenciais', brl.format(g)], ['Meses de cobertura', dec.format(m)], ['Já guardado', brl.format(j)], ['Quanto falta', brl.format(falta)]];
    if (!bad(ap) && ap > 0) items.push(['Tempo para completar guardando ' + brl.format(ap) + ' por mês', falta === 0 ? 'Meta já atingida' : Math.ceil(falta / ap) + ' meses (sem contar rendimento)']);
    return {
      big: ['Sua reserva de emergência', brl.format(meta)],
      items: items,
      share: 'Minha reserva de emergência ideal é de ' + brl.format(meta) + ' (' + dec.format(m) + ' meses de gastos). Calcule a sua:'
    };
  };

  CALC['valor-livre'] = function () {
    var r = n('renda'), fx = n('fixas'), g = n('guardar'), gs = n('gasto'), d = n('dias');
    if (isNaN(g)) g = 0;
    if (isNaN(gs)) gs = 0;
    if (bad(r, fx, d) || r < 0 || fx < 0 || g < 0 || gs < 0 || d < 1) return null;
    var livre = r - fx - g - gs, dia = livre / d;
    return {
      big: ['Você pode gastar por dia', brl.format(Math.max(dia, 0))],
      items: [['Renda do mês', brl.format(r)], ['Contas fixas', brl.format(fx)], ['Para guardar', brl.format(g)], ['Já gasto no mês', brl.format(gs)], ['Valor Livre do mês', brl.format(livre)], ['Dias que faltam', dec.format(d)]].concat(livre < 0 ? [['Atenção', 'O mês já passou da renda em ' + brl.format(-livre)]] : []),
      share: livre < 0 ? 'Fiz as contas: meu mês já passou da renda em ' + brl.format(-livre) + '. Calcule o seu Valor Livre:' : 'Pelo Método Valor Livre, posso gastar ' + brl.format(dia) + ' por dia até o fim do mês. Calcule o seu:'
    };
  };

  CALC['regra-50-30-20'] = function () {
    var r = n('renda');
    if (bad(r) || r <= 0) return null;
    return {
      big: ['Poupança e dívidas (20%)', brl.format(r * 0.2)],
      items: [['Renda líquida', brl.format(r)], ['Necessidades (50%)', brl.format(r * 0.5)], ['Desejos (30%)', brl.format(r * 0.3)], ['Poupança e dívidas (20%)', brl.format(r * 0.2)]],
      share: 'Pela regra 50/30/20, com renda de ' + brl.format(r) + ': ' + brl.format(r * 0.5) + ' para necessidades, ' + brl.format(r * 0.3) + ' para desejos e ' + brl.format(r * 0.2) + ' para guardar. Calcule a sua:'
    };
  };

  CALC['desconto'] = function () {
    var p = n('preco'), d = n('desc');
    if (bad(p, d) || p < 0 || d < 0 || d > 100) return null;
    var f = p * (1 - d / 100);
    return {
      big: ['Preço final', brl.format(f)],
      items: [['Preço original', brl.format(p)], ['Desconto', pct(d)], ['Você economiza', brl.format(p - f)]],
      share: brl.format(p) + ' com ' + pct(d) + ' de desconto fica ' + brl.format(f) + ' (economia de ' + brl.format(p - f) + '). Calcule o seu desconto:'
    };
  };

  // ---- salário líquido. TABELAS 2026: confira na Receita Federal / Previdência e atualize aqui quando mudarem ----
  var TAB = {
    inss: [[1621.00, 0.075], [2902.84, 0.09], [4354.27, 0.12], [8475.55, 0.14]],
    irrf: [[2428.80, 0, 0], [2826.65, 0.075, 182.16], [3751.05, 0.15, 394.16], [4664.68, 0.225, 675.49], [Infinity, 0.275, 908.73]],
    dependente: 189.59, simplificado: 564.80, isencaoAte: 5000, redutorAte: 7350, redutorA: 978.62, redutorB: 0.133145
  };
  CALC['salario-liquido'] = function () {
    var b = n('bruto'), dep = n('dependentes'), out = n('outros');
    if (isNaN(dep)) dep = 0;
    if (isNaN(out)) out = 0;
    if (bad(b) || b <= 0 || dep < 0 || out < 0) return null;
    var inss = 0, ant = 0, k;
    for (k = 0; k < TAB.inss.length; k++) { if (b > ant) inss += (Math.min(b, TAB.inss[k][0]) - ant) * TAB.inss[k][1]; ant = TAB.inss[k][0]; }
    var ded = Math.max(inss + Math.round(dep) * TAB.dependente, TAB.simplificado);
    var base = Math.max(b - ded, 0), irrf = 0;
    for (k = 0; k < TAB.irrf.length; k++) { if (base <= TAB.irrf[k][0]) { irrf = Math.max(base * TAB.irrf[k][1] - TAB.irrf[k][2], 0); break; } }
    if (b <= TAB.isencaoAte) irrf = 0;
    else if (b <= TAB.redutorAte) irrf = Math.max(irrf - (TAB.redutorA - TAB.redutorB * b), 0);
    var liq = b - inss - irrf - out;
    return {
      big: ['Salário líquido estimado', brl.format(liq)],
      items: [['Salário bruto', brl.format(b)], ['INSS', '− ' + brl.format(inss)], ['Imposto de Renda (IRRF)', '− ' + brl.format(irrf)], ['Outros descontos', '− ' + brl.format(out)], ['Descontos sobre o bruto', pct((b - liq) / b * 100)]],
      share: 'Com salário bruto de ' + brl.format(b) + ', o líquido estimado é de ' + brl.format(liq) + ' (INSS ' + brl.format(inss) + ' e IRRF ' + brl.format(irrf) + '). Estimativa.'
    };
  };

  // ---------------------------------------------------------------- tela
  var chave = document.body.getAttribute('data-calc');
  if (!chave || !CALC[chave]) return;
  var last = null;

  function render() {
    var r = CALC[chave]();
    var box = $('res');
    last = r;
    if (!r) {
      box.innerHTML = '<p class="aviso">Preencha os campos com números válidos para ver o resultado.</p>';
      return;
    }
    var h = '<p class="aviso" style="margin:0">' + r.big[0] + '</p><div class="big">' + r.big[1] + '</div><dl class="itens">';
    r.items.forEach(function (it) { h += '<div><dt>' + it[0] + '</dt><dd>' + it[1] + '</dd></div>'; });
    h += '</dl>';
    if (r.table) {
      h += '<details><summary>Ver tabela mês a mês</summary><div class="tw"><table><thead><tr>';
      r.table.head.forEach(function (t) { h += '<th scope="col">' + t + '</th>'; });
      h += '</tr></thead><tbody>';
      r.table.rows.forEach(function (row) { h += '<tr>' + row.map(function (c) { return '<td>' + c + '</td>'; }).join('') + '</tr>'; });
      h += '</tbody></table></div></details>';
    }
    box.innerHTML = h;
  }

  var form = $('form');
  form.addEventListener('input', render);
  form.addEventListener('change', render);
  form.addEventListener('submit', function (e) { e.preventDefault(); render(); });
  var bc = $('calcular');
  if (bc) bc.addEventListener('click', render);

  if (chave === 'porcentagem') {
    var sel = $('modo');
    var rotulos = function () {
      var m = MODOS[parseInt(sel.value, 10)];
      $('la').textContent = m[1];
      $('lb').textContent = m[2];
    };
    sel.addEventListener('change', rotulos);
    rotulos();
  }

  var sh = $('compartilhar');
  if (sh) sh.addEventListener('click', function () {
    var r = last || CALC[chave]();
    if (!r) return;
    var url = 'https://victorinofinancas.com.br' + location.pathname.replace(/\/?$/, '');
    window.open('https://wa.me/?text=' + encodeURIComponent(r.share + ' Faça a sua: ' + url), '_blank', 'noopener');
  });

  render();
})();
