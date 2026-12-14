(function(){
'use strict';
var $=function(id){return document.getElementById(id)};
var brl=new Intl.NumberFormat('pt-BR',{style:'currency',currency:'BRL'});
var PRESETS={poupanca:6.17,cdb:10.5};
var f=['inicial','aporte','taxa','anos'].reduce(function(o,k){o[k]=$(k);return o},{});
function num(el,def){var v=parseFloat(String(el.value).replace(',','.'));return isFinite(v)&&v>=0?v:def}
function calc(){
  var inicial=num(f.inicial,0),aporte=num(f.aporte,0),taxa=num(f.taxa,0),anos=Math.min(Math.max(Math.round(num(f.anos,1)),1),60);
  var i=Math.pow(1+taxa/100,1/12)-1,saldo=inicial,rows=[];
  for(var m=1;m<=anos*12;m++){saldo=(saldo+aporte)*(1+i);if(m%12===0){var inv=inicial+aporte*m;rows.push({ano:m/12,inv:inv,juros:saldo-inv,saldo:saldo})}}
  return {rows:rows,total:saldo,inv:inicial+aporte*anos*12,anos:anos,aporte:aporte,taxa:taxa};
}
var cur=0,raf;
function countTo(el,to){cancelAnimationFrame(raf);var from=cur,t0=null;
  if(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches){el.textContent=brl.format(to);cur=to;return}
  (function step(t){if(!t0)t0=t;var p=Math.min((t-t0)/600,1),e=1-Math.pow(1-p,3);cur=from+(to-from)*e;el.textContent=brl.format(cur);if(p<1)raf=requestAnimationFrame(step);else{cur=to;el.textContent=brl.format(to)}})(performance.now());
}
function chart(r){
  var W=600,H=220,pad=24,max=Math.max.apply(null,r.rows.map(function(x){return x.saldo}))||1,n=r.rows.length,bw=(W-pad*2)/n,g='';
  r.rows.forEach(function(x,k){var h1=(H-40)*x.inv/max,h2=(H-40)*x.juros/max,xx=pad+k*bw+bw*.12,w=bw*.76;
    g+='<rect x="'+xx+'" y="'+(H-20-h1)+'" width="'+w+'" height="'+h1+'" fill="#5d7230"/><rect x="'+xx+'" y="'+(H-20-h1-h2)+'" width="'+w+'" height="'+h2+'" fill="#c8f25a"/>';
    if(n<=15||k%Math.ceil(n/12)===0)g+='<text x="'+(xx+w/2)+'" y="'+(H-5)+'" fill="#a7b0b8" font-size="11" text-anchor="middle">'+x.ano+'</text>'});
  $('grafico').innerHTML='<svg class="chart" viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Gráfico de barras da evolução do saldo ano a ano: parte guardada e parte de juros">'+g+'</svg><p class="aviso"><span style="color:#5d7230">■</span> Guardado do bolso &nbsp; <span style="color:#c8f25a">■</span> Juros</p>';
}
var last;
function render(){
  var r=last=calc();
  countTo($('total'),r.total);
  $('guardado').textContent=brl.format(r.inv);
  $('juros').textContent=brl.format(r.total-r.inv);
  $('resumo').textContent='Guardando '+brl.format(r.aporte)+' por mês a '+String(r.taxa).replace('.',',')+'% ao ano por '+r.anos+(r.anos===1?' ano':' anos')+', o saldo simulado é de '+brl.format(r.total)+'.';
  chart(r);
  $('tbody').innerHTML=r.rows.map(function(x){return '<tr><td>'+x.ano+'</td><td>'+brl.format(x.inv)+'</td><td>'+brl.format(x.juros)+'</td><td>'+brl.format(x.saldo)+'</td></tr>'}).join('');
}
['inicial','aporte','taxa','anos'].forEach(function(k){f[k].addEventListener('input',function(){if(k==='taxa')$('preset').value='custom';render()})});
$('preset').addEventListener('change',function(){var v=this.value;if(PRESETS[v]!==undefined){f.taxa.value=PRESETS[v]}render()});
$('calcular').addEventListener('click',render);
$('form').addEventListener('submit',function(e){e.preventDefault();render()});
$('compartilhar').addEventListener('click',function(){
  var r=last||calc();
  var txt='Simulei juros compostos: guardando '+brl.format(r.aporte)+' por mês a '+String(r.taxa).replace('.',',')+'% ao ano por '+r.anos+' anos, chego a '+brl.format(r.total)+' (simulação, sem garantia). Faça a sua: https://victorinofinancas.com.br/calculadora-juros-compostos';
  window.open('https://wa.me/?text='+encodeURIComponent(txt),'_blank','noopener');
});
render();
})();
