import json, os, re
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SITE = 'https://victorinofinancas.com.br'
PLAY = 'https://play.google.com/store/apps/details?id=br.com.victorinoeng.financas&hl=pt_BR'
HOJE = '2026-12-14'

def brl(x):
    s = f'{x:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
    return 'R$ ' + s
def num(x, d=2):
    return f'{x:,.{d}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')

# ---------- exemplos calculados (os mesmos números que a calculadora mostra) ----------
pv, i, n_ = 50000, 0.012, 48
pmt = pv * i / (1 - (1 + i) ** -n_)
tot_price = pmt * n_
am = pv / n_
sac_first = am + pv * i
sac_last = am + am * i
sac_juros = i * pv * (n_ + 1) / 2
im = (1.1) ** (1 / 12) - 1
guardar = 100000 / (((1 + im) ** 120 - 1) / im * (1 + im))
comp12 = 10000 * 1.01 ** 12
anual_de_1 = (1.01 ** 12 - 1) * 100
mensal_de_10 = ((1.1) ** (1 / 12) - 1) * 100

# ---------- catálogo ----------
ICON = {
 'compostos': '<path d="M3 17l6-6 4 4 8-8"/><path d="M14 7h7v7"/>',
 'simples': '<path d="M4 20h16"/><path d="M6 16l4-4 3 3 5-6"/>',
 'taxa': '<path d="M7 7h11l-3-3"/><path d="M17 17H6l3 3"/>',
 'guardar': '<path d="M5 9a7 5 0 0 1 14 0v3a7 5 0 0 1-14 0z"/><path d="M12 14v5M9 19h6"/>',
 'price': '<path d="M3 21h18M5 21V9l7-5 7 5v12"/><path d="M9 21v-6h6v6"/>',
 'sac': '<path d="M3 21h18M5 21V9l7-5 7 5v12"/><path d="M8 14h8"/>',
 'pct': '<path d="M19 5L5 19"/><circle cx="7" cy="7" r="2"/><circle cx="17" cy="17" r="2"/>',
 'tres': '<path d="M4 8h6M7 5v6M14 8h6M4 17h6M14 15l6 4M20 15l-6 4"/>',
 'combustivel': '<path d="M4 20V5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v15M3 20h12"/><path d="M14 9h2a2 2 0 0 1 2 2v5a1.5 1.5 0 0 0 3 0V8l-3-3"/>',
 'salario': '<path d="M3 7h18v10H3z"/><circle cx="12" cy="12" r="2.5"/><path d="M6 10v.01M18 14v.01"/>',
 'reserva': '<path d="M12 3l8 3v6c0 4.5-3.2 7.9-8 9-4.8-1.1-8-4.5-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
}

CALCS = [
 dict(key='juros-compostos', slug='calculadora-juros-compostos', icon='compostos', grupo='Investimentos e juros',
      nome='Calculadora de Juros Compostos', curto='Juros Compostos', desc='Simule aportes mensais e veja o dinheiro crescer ano a ano.'),
 dict(key='juros-simples', slug='calculadora-juros-simples', icon='simples', grupo='Investimentos e juros',
      nome='Calculadora de Juros Simples', curto='Juros Simples', desc='Calcule juros e montante sobre o capital inicial, sem juros sobre juros.'),
 dict(key='taxa-equivalente', slug='conversor-juros-anual-mensal', icon='taxa', grupo='Investimentos e juros',
      nome='Conversor de Juros Anual em Mensal', curto='Taxa Anual ↔ Mensal', desc='Converta taxa anual em mensal (e o contrário) pela taxa equivalente.'),
 dict(key='quanto-guardar', slug='calculadora-quanto-guardar-por-mes', icon='guardar', grupo='Investimentos e juros',
      nome='Quanto Guardar por Mês', curto='Quanto Guardar por Mês', desc='Descubra quanto guardar por mês para juntar o valor que você quer.'),
 dict(key='price', slug='simulador-financiamento-tabela-price', icon='price', grupo='Financiamentos',
      nome='Simulador de Financiamento Tabela Price', curto='Financiamento Tabela Price', desc='Parcela fixa, total de juros e tabela mês a mês.'),
 dict(key='sac', slug='simulador-financiamento-sac', icon='sac', grupo='Financiamentos',
      nome='Simulador de Financiamento SAC', curto='Financiamento SAC', desc='Parcelas que diminuem, com amortização fixa e tabela completa.'),
 dict(key='porcentagem', slug='calculadora-de-porcentagem', icon='pct', grupo='Dia a dia',
      nome='Calculadora de Porcentagem', curto='Porcentagem', desc='Porcentagem de um valor, aumento, desconto e variação percentual.'),
 dict(key='regra-de-tres', slug='calculadora-regra-de-tres', icon='tres', grupo='Dia a dia',
      nome='Calculadora de Regra de Três', curto='Regra de Três', desc='Regra de três simples, direta e inversa, passo a passo.'),
 dict(key='alcool-gasolina', slug='calculadora-alcool-ou-gasolina', icon='combustivel', grupo='Dia a dia',
      nome='Álcool ou Gasolina?', curto='Álcool ou Gasolina', desc='Veja qual combustível compensa pela regra dos 70%.'),
 dict(key='salario-liquido', slug='calculadora-salario-liquido', icon='salario', grupo='Dia a dia',
      nome='Calculadora de Salário Líquido', curto='Salário Líquido', desc='Estime INSS, Imposto de Renda e o salário que cai na conta.'),
 dict(key='cem-mil', slug='quanto-guardar-para-juntar-100-mil', engine='quanto-guardar', icon='guardar', grupo='Investimentos e juros',
      nome='Quanto Guardar para Juntar 100 Mil', curto='Juntar 100 Mil', desc='Quanto guardar por mês para chegar a R$ 100 mil no prazo que você escolher.'),
 dict(key='reserva', slug='calculadora-reserva-de-emergencia', icon='reserva', grupo='Dia a dia',
      nome='Calculadora de Reserva de Emergência', curto='Reserva de Emergência', desc='Descubra quanto guardar para ficar protegido de imprevistos.'),

 dict(key='valor-livre', slug='quanto-posso-gastar-por-dia', icon='reserva', grupo='Dia a dia',
      nome='Quanto Posso Gastar por Dia?', curto='Quanto Posso Gastar por Dia', desc='O Método Valor Livre: descubra quanto sobra para gastar por dia no mês.'),
 dict(key='regra-50-30-20', slug='regra-50-30-20-calculadora', icon='pct', grupo='Dia a dia',
      nome='Calculadora da Regra 50/30/20', curto='Regra 50/30/20', desc='Divida sua renda em necessidades, desejos e poupança.'),
 dict(key='desconto', slug='calculadora-desconto', icon='pct', grupo='Dia a dia',
      nome='Calculadora de Desconto', curto='Desconto', desc='Veja o preço final e quanto você economiza com um desconto.'),
]
BYKEY = {c['key']: c for c in CALCS}
PFXMAP = {'juros-compostos':'compostos','juros-simples':'simples','taxa-equivalente':'taxa','quanto-guardar':'guardar','price':'price','sac':'sac','porcentagem':'pct','regra-de-tres':'tres','alcool-gasolina':'alcool','reserva':'reserva','salario-liquido':'salario','cem-mil':'cemmil','valor-livre':'valorlivre','regra-50-30-20':'r503020','desconto':'desconto'}

TITLE = {
 'juros-simples': 'Calculadora de Juros Simples Grátis',
 'taxa-equivalente': 'Conversor de Juros Anual em Mensal',
 'quanto-guardar': 'Quanto Guardar por Mês? Calculadora',
 'price': 'Simulador Financiamento Tabela Price',
 'sac': 'Simulador de Financiamento SAC',
 'porcentagem': 'Calculadora de Porcentagem Online',
 'regra-de-tres': 'Calculadora de Regra de Três Simples',
 'alcool-gasolina': 'Álcool ou Gasolina? Calculadora Grátis',
 'reserva': 'Calculadora de Reserva de Emergência',
 'salario-liquido': 'Calculadora de Salário Líquido 2026',
 'cem-mil': 'Quanto Guardar para Juntar 100 Mil',
 'valor-livre': 'Quanto Posso Gastar por Dia? Calcule',
 'regra-50-30-20': 'Calculadora da Regra 50/30/20',
 'desconto': 'Calculadora de Desconto Online',
}

def F(id, label, value='', step='any', mode='decimal', min_='0', extra=''):
    return dict(t='in', id=id, label=label, value=value, step=step, mode=mode, min=min_, extra=extra)
def S(id, label, opts):
    return dict(t='sel', id=id, label=label, opts=opts)

# ---------- conteúdo por calculadora ----------
P = {}

P['juros-simples'] = dict(
 h1='Calculadora de Juros Simples',
 lead='Calcule os juros e o montante de uma aplicação ou dívida com juros simples. Resultado na hora, sem cadastro.',
 meta='Calculadora de juros simples grátis: informe capital, taxa e prazo e veja juros e montante na hora, com comparação com juros compostos.',
 campos=[F('capital', 'Capital inicial (R$)', '10000'), F('taxa', 'Taxa de juros (%)', '1'),
         S('taxaUn', 'A taxa é', [('mes', 'ao mês'), ('ano', 'ao ano')]),
         F('prazo', 'Prazo', '12', step='any'), S('prazoUn', 'O prazo é em', [('mes', 'meses'), ('ano', 'anos')])],
 secoes=[
  ('O que são juros simples?', '<p>Juros simples são aqueles calculados <strong>sempre sobre o capital inicial</strong>. O valor dos juros é o mesmo em todos os períodos, porque o rendimento de um mês não entra na base de cálculo do mês seguinte. Por isso o crescimento do dinheiro é uma linha reta.</p><p>Eles aparecem em operações de curto prazo, em alguns descontos de títulos e em multas por atraso. Para prazos longos e investimentos, o mais comum são os juros compostos.</p>'),
  ('Fórmula dos juros simples', '<p><strong>J = C × i × t</strong> e <strong>M = C + J</strong>, em que J são os juros, C é o capital inicial, i é a taxa por período (em decimal), t é o número de períodos e M é o montante final.</p><p>A taxa e o prazo precisam estar na mesma unidade. Quando a taxa é anual e o prazo é em meses, a calculadora converte a taxa dividindo por 12 (taxa proporcional).</p>'),
  ('Exemplo prático', f'<p>Um capital de <strong>R$ 10.000,00</strong> a <strong>1% ao mês</strong> por <strong>12 meses</strong> rende R$ 10.000 × 0,01 × 12 = <strong>R$ 1.200,00</strong> de juros, e o montante é de <strong>R$ 11.200,00</strong>.</p><p>No mesmo prazo e taxa, com juros compostos o montante seria de {brl(comp12)}. A diferença cresce quanto maior for o prazo.</p>'),
  ('Como usar a calculadora', '<ol><li>Digite o <strong>capital inicial</strong>.</li><li>Informe a <strong>taxa</strong> e escolha se ela é ao mês ou ao ano.</li><li>Informe o <strong>prazo</strong> e se ele é em meses ou anos.</li><li>Veja os juros, o montante e a comparação com juros compostos.</li></ol>'),
  ('Cuidados ao simular', '<ul><li>Misturar unidades (taxa ao ano com prazo em meses) sem converter dá resultado errado.</li><li>Em dívidas e investimentos de longo prazo, o mais comum é a capitalização composta, que rende (ou cobra) mais.</li><li>Impostos, tarifas e inflação não entram no cálculo.</li></ul>'),
 ],
 faq=[
  ('O que são juros simples?', 'Juros simples são juros calculados apenas sobre o capital inicial. O valor dos juros é igual em todos os períodos, e o crescimento é linear.'),
  ('Como calcular juros simples?', 'Multiplique o capital pela taxa (em decimal) e pelo número de períodos: J = C × i × t. Some os juros ao capital para achar o montante.'),
  ('Qual a diferença entre juros simples e compostos?', 'Nos simples, os juros incidem só sobre o capital inicial. Nos compostos, incidem sobre o saldo atualizado, incluindo juros anteriores, e o crescimento é exponencial.'),
  ('Quanto rendem R$ 10.000 a 1% ao mês em 12 meses com juros simples?', 'Rendem R$ 1.200,00 de juros, chegando a R$ 11.200,00. É uma simulação, sem garantia de rendimento.'),
 ],
 rel=['juros-compostos', 'taxa-equivalente', 'porcentagem'],
)

P['taxa-equivalente'] = dict(
 h1='Conversor de Juros Anual em Mensal',
 lead='Converta taxa de juros anual em mensal, ou mensal em anual, pela taxa equivalente de juros compostos.',
 meta='Converta juros anual em mensal (e mensal em anual) pela taxa equivalente. Calculadora grátis, com fórmula e exemplo, sem cadastro.',
 campos=[S('modo', 'O que converter?', [('anual', 'Taxa anual em mensal'), ('mensal', 'Taxa mensal em anual')]), F('taxa', 'Taxa (%)', '10')],
 secoes=[
  ('Taxa equivalente: o que é?', '<p>Duas taxas são <strong>equivalentes</strong> quando, aplicadas ao mesmo capital pelo mesmo tempo total, geram o mesmo montante. É a conversão correta entre períodos diferentes em juros compostos, porque os juros do mês entram na base do mês seguinte.</p><p>Por isso 12% ao ano <strong>não</strong> equivalem a 1% ao mês: dividir por 12 (taxa proporcional) ignora o efeito dos juros sobre juros.</p>'),
  ('Fórmulas de conversão', '<ul><li><strong>Anual para mensal:</strong> taxa mensal = (1 + taxa anual)^(1/12) − 1</li><li><strong>Mensal para anual:</strong> taxa anual = (1 + taxa mensal)^12 − 1</li></ul><p>As taxas entram em decimal nas contas (10% = 0,10). A calculadora faz essa conversão para você.</p>'),
  ('Exemplos', f'<ul><li><strong>10% ao ano</strong> equivalem a <strong>{num(mensal_de_10, 4)}% ao mês</strong>.</li><li><strong>1% ao mês</strong> equivalem a <strong>{num(anual_de_1, 4)}% ao ano</strong>, e não 12%.</li></ul>'),
  ('Quando usar', '<p>Use a conversão ao comparar um investimento com taxa anual e um financiamento com taxa mensal, ao montar uma simulação de juros compostos ou ao conferir o que um banco cobra. Compare sempre as taxas na mesma unidade.</p>'),
 ],
 faq=[
  ('Como converter juros anual em mensal?', 'Use a taxa equivalente: taxa mensal = (1 + taxa anual)^(1/12) − 1, com a taxa em decimal. Por exemplo, 10% ao ano equivalem a cerca de 0,7974% ao mês.'),
  ('Como converter juros mensal em anual?', 'Use taxa anual = (1 + taxa mensal)^12 − 1. Por exemplo, 1% ao mês equivalem a cerca de 12,6825% ao ano.'),
  ('12% ao ano é 1% ao mês?', 'Não em juros compostos. 1% ao mês equivale a cerca de 12,68% ao ano. Dividir 12% por 12 dá a taxa proporcional, que ignora os juros sobre juros.'),
  ('Qual a diferença entre taxa equivalente e proporcional?', 'A proporcional apenas divide ou multiplica a taxa (anual ÷ 12). A equivalente considera a capitalização composta e gera o mesmo montante no fim do período.'),
 ],
 rel=['juros-compostos', 'juros-simples', 'price'],
)

P['quanto-guardar'] = dict(
 h1='Quanto Guardar por Mês para Juntar Dinheiro',
 lead='Informe sua meta, o prazo e uma taxa de rendimento e descubra quanto guardar por mês para chegar lá.',
 meta='Descubra quanto guardar por mês para juntar R$ 100 mil ou qualquer meta. Calculadora grátis com juros compostos, sem cadastro.',
 campos=[F('meta', 'Meta (R$)', '100000'), F('inicial', 'Valor que você já tem (R$)', '0'), F('taxa', 'Taxa de juros anual (%)', '10'), F('anos', 'Prazo (anos)', '10')],
 secoes=[
  ('Como funciona o cálculo', '<p>A calculadora faz o caminho inverso da calculadora de juros compostos: em vez de informar o aporte e ver o total, você informa a <strong>meta</strong> e o <strong>prazo</strong>, e ela mostra quanto precisa ser guardado <strong>por mês</strong>.</p><p>A taxa anual é convertida em mensal por (1 + taxa anual)^(1/12) − 1 e os aportes são considerados no início de cada mês, o mesmo critério da nossa <a href="/calculadora-juros-compostos">calculadora de juros compostos</a>.</p>'),
  ('Exemplo: juntar R$ 100 mil', f'<p>Para juntar <strong>R$ 100.000,00</strong> em <strong>10 anos</strong>, com uma taxa simulada de <strong>10% ao ano</strong> e sem valor inicial, o aporte necessário é de cerca de <strong>{brl(guardar)} por mês</strong>. Desse total, {brl(guardar * 120)} saem do seu bolso e o restante vem dos juros simulados.</p><p>Se a taxa fosse zero, seria preciso guardar R$ 833,33 por mês (R$ 100.000 ÷ 120). Os juros diminuem bastante o esforço mensal, mas não são garantidos.</p>'),
  ('Como usar', '<ol><li>Digite a <strong>meta</strong> que quer alcançar.</li><li>Se já tem algum valor guardado, informe em <strong>valor que você já tem</strong>.</li><li>Escolha uma <strong>taxa anual</strong> realista para simular. Use um valor conservador.</li><li>Defina o <strong>prazo em anos</strong> e veja o aporte mensal.</li></ol>'),
  ('Dicas para tirar o plano do papel', '<ul><li>Teste taxas diferentes: o aporte necessário muda bastante com a taxa e o prazo.</li><li>Prazos maiores reduzem o valor mensal, mas exigem constância.</li><li>Antes de definir o aporte, saiba quanto sobra no seu mês depois das contas fixas e dos gastos do dia a dia.</li></ul>'),
 ],
 faq=[
  ('Quanto preciso guardar por mês para juntar R$ 100 mil?', f'Em uma simulação com 10% ao ano por 10 anos, cerca de {brl(guardar)} por mês. Sem juros, seriam R$ 833,33 por mês. O resultado real depende da taxa obtida e não é garantido.'),
  ('Como calcular quanto guardar por mês para uma meta?', 'Converta a taxa anual em mensal, calcule o fator de acumulação dos aportes no prazo e divida o valor que falta (meta menos o que o valor inicial renderia) por esse fator. A calculadora faz tudo isso.'),
  ('Quanto tempo leva para juntar 100 mil?', 'Depende do aporte e da taxa. Guardando cerca de R$ 496 por mês a 10% ao ano, leva 10 anos em simulação. Guardando mais por mês, o prazo diminui.'),
  ('Que taxa devo usar na simulação?', 'Use uma taxa conservadora e teste mais de um cenário. As taxas mudam ao longo do tempo e não há garantia de rendimento.'),
 ],
 rel=['juros-compostos', 'reserva', 'taxa-equivalente'],
)

PRICE_EX = f'<p>Financiar <strong>R$ 50.000,00</strong> em <strong>48 meses</strong> a <strong>1,2% ao mês</strong> na Tabela Price resulta em uma parcela fixa de cerca de <strong>{brl(pmt)}</strong>. No total, você paga {brl(tot_price)}, dos quais {brl(tot_price - pv)} são juros.</p>'
P['price'] = dict(
 h1='Simulador de Financiamento pela Tabela Price',
 lead='Descubra o valor da parcela fixa, o total de juros e veja a tabela mês a mês do seu financiamento.',
 meta='Simule o financiamento pela Tabela Price: parcela fixa, total de juros e tabela mês a mês. Simulador grátis, sem cadastro.',
 campos=[F('valor', 'Valor financiado (R$)', '50000'), F('taxa', 'Taxa de juros mensal (%)', '1.2'), F('prazo', 'Prazo (meses)', '48', step='1', mode='numeric')],
 secoes=[
  ('O que é a Tabela Price?', '<p>A Tabela Price (ou sistema francês de amortização) é um modelo de financiamento em que <strong>todas as parcelas têm o mesmo valor</strong>. No começo, a maior parte da parcela é de juros; com o tempo, a parte que amortiza a dívida vai crescendo.</p><p>É muito usada em financiamento de veículos, crédito pessoal e em parte dos financiamentos imobiliários, por facilitar o planejamento: a parcela não muda.</p>'),
  ('Fórmula da parcela', '<p><strong>PMT = PV × i ÷ (1 − (1 + i)^−n)</strong>, em que PMT é a parcela, PV é o valor financiado, i é a taxa mensal (em decimal) e n é o número de parcelas.</p><p>Cada mês, os juros são calculados sobre o saldo devedor. A amortização é a parcela menos os juros, e o saldo diminui nesse valor.</p>'),
  ('Exemplo prático', PRICE_EX + '<p>Compare com o <a href="/simulador-financiamento-sac">financiamento SAC</a>, em que as parcelas começam maiores e diminuem.</p>'),
  ('Como usar o simulador', '<ol><li>Informe o <strong>valor financiado</strong> (o que o banco empresta, já descontada a entrada).</li><li>Digite a <strong>taxa de juros mensal</strong> do contrato.</li><li>Informe o <strong>prazo em meses</strong>.</li><li>Veja a parcela, o total pago e abra a tabela mês a mês.</li></ol>'),
  ('O que não está no cálculo', '<p>O simulador considera apenas juros e amortização. Seguros, tarifas, IOF e outros encargos aumentam o custo real do financiamento. Para comparar propostas, peça sempre o <strong>Custo Efetivo Total (CET)</strong> ao banco.</p>'),
 ],
 faq=[
  ('O que é a Tabela Price?', 'É um sistema de amortização em que todas as parcelas têm o mesmo valor. No início a parcela é composta majoritariamente por juros, e a amortização cresce ao longo do tempo.'),
  ('Como calcular a parcela pela Tabela Price?', 'Use PMT = PV × i ÷ (1 − (1 + i)^−n), com a taxa mensal em decimal. Por exemplo, R$ 50.000 em 48 meses a 1,2% ao mês dão parcela de cerca de R$ 1.376,38.'),
  ('Qual a diferença entre Price e SAC?', 'Na Price a parcela é fixa e o total de juros é maior. No SAC a amortização é fixa e a parcela começa mais alta e diminui, com menos juros no total.'),
  ('A simulação inclui seguros e tarifas?', 'Não. Considera só juros e amortização. Para o custo real, consulte o Custo Efetivo Total (CET) informado pelo banco.'),
 ],
 rel=['sac', 'taxa-equivalente', 'juros-compostos'],
)

P['sac'] = dict(
 h1='Simulador de Financiamento pelo SAC',
 lead='Veja a primeira e a última parcela, o total de juros e a tabela completa do financiamento pelo Sistema de Amortização Constante.',
 meta='Simule o financiamento pelo SAC: primeira parcela, última parcela, total de juros e tabela mês a mês. Simulador grátis e sem cadastro.',
 campos=[F('valor', 'Valor financiado (R$)', '50000'), F('taxa', 'Taxa de juros mensal (%)', '1.2'), F('prazo', 'Prazo (meses)', '48', step='1', mode='numeric')],
 secoes=[
  ('O que é o SAC?', '<p>No Sistema de Amortização Constante (SAC), <strong>a amortização do saldo devedor é igual todos os meses</strong>. Como os juros incidem sobre um saldo que diminui, a parcela é maior no início e vai caindo ao longo do contrato.</p><p>É o sistema usado em muitos financiamentos imobiliários. Costuma ter menos juros no total do que a Tabela Price, mas exige uma parcela inicial mais alta.</p>'),
  ('Como é calculado', '<ul><li><strong>Amortização mensal</strong> = valor financiado ÷ número de parcelas.</li><li><strong>Juros do mês</strong> = saldo devedor × taxa mensal.</li><li><strong>Parcela</strong> = amortização + juros do mês.</li></ul><p>O total de juros do contrato é i × PV × (n + 1) ÷ 2.</p>'),
  ('Exemplo prático', f'<p>Financiando <strong>R$ 50.000,00</strong> em <strong>48 meses</strong> a <strong>1,2% ao mês</strong>, a amortização é de R$ 1.041,67 por mês. A primeira parcela é de <strong>{brl(sac_first)}</strong> e a última, de <strong>{brl(sac_last)}</strong>. O total de juros é de {brl(sac_juros)} e o total pago, {brl(pv + sac_juros)}.</p><p>Na <a href="/simulador-financiamento-tabela-price">Tabela Price</a>, com os mesmos dados, os juros somam {brl(tot_price - pv)}.</p>'),
  ('Como usar o simulador', '<ol><li>Informe o <strong>valor financiado</strong>.</li><li>Digite a <strong>taxa mensal</strong> do contrato.</li><li>Defina o <strong>prazo em meses</strong>.</li><li>Confira a primeira e a última parcela e abra a tabela completa.</li></ol>'),
  ('O que não está no cálculo', '<p>Seguros, tarifas, IOF e correções (como TR ou IPCA em contratos imobiliários) não entram na simulação. Peça o Custo Efetivo Total (CET) para comparar propostas.</p>'),
 ],
 faq=[
  ('O que é o sistema SAC?', 'É o Sistema de Amortização Constante: a amortização é a mesma todo mês, os juros diminuem com o saldo devedor e, por isso, as parcelas começam mais altas e vão caindo.'),
  ('Como calcular a parcela do SAC?', 'Divida o valor financiado pelo número de parcelas para achar a amortização e some os juros do mês (saldo devedor × taxa mensal). A parcela diminui a cada mês.'),
  ('SAC ou Price: qual paga menos juros?', 'O SAC costuma pagar menos juros no total, porque amortiza o saldo mais rápido. Em compensação, as primeiras parcelas são mais altas do que as da Price.'),
  ('Quanto fica a primeira parcela de R$ 50.000 em 48 meses a 1,2% ao mês?', f'Fica em cerca de {brl(sac_first)}, caindo até {brl(sac_last)} na última parcela, em uma simulação sem seguros e tarifas.'),
 ],
 rel=['price', 'taxa-equivalente', 'quanto-guardar'],
)

P['porcentagem'] = dict(
 h1='Calculadora de Porcentagem',
 lead='Calcule porcentagem de um valor, aumento, desconto e variação percentual de forma rápida.',
 meta='Calculadora de porcentagem online: quanto é X% de Y, aumento, desconto e variação percentual. Grátis, rápida e sem cadastro.',
 campos=[S('modo', 'O que calcular?', [('0', 'Quanto é X% de Y?'), ('1', 'X é quantos % de Y?'), ('2', 'Aumento de X% sobre Y'), ('3', 'Desconto de X% sobre Y'), ('4', 'Variação percentual de A para B')]),
         dict(t='in', id='a', label='X', value='15', step='any', mode='decimal', min='', extra='', lid='la'),
         dict(t='in', id='b', label='Y', value='200', step='any', mode='decimal', min='', extra='', lid='lb')],
 secoes=[
  ('Como calcular porcentagem', '<p>Porcentagem é uma fração de 100. Para achar <strong>X% de Y</strong>, divida X por 100 e multiplique por Y: <strong>X ÷ 100 × Y</strong>. Por exemplo, 15% de 200 é 15 ÷ 100 × 200 = <strong>30</strong>.</p>'),
  ('Aumento e desconto', '<ul><li><strong>Aumento de X%:</strong> valor final = Y × (1 + X ÷ 100). Um produto de R$ 150 com aumento de 10% passa a custar R$ 165.</li><li><strong>Desconto de X%:</strong> valor final = Y × (1 − X ÷ 100). Um produto de R$ 150 com 20% de desconto sai por <strong>R$ 120</strong>.</li></ul>'),
  ('Variação percentual', '<p>Para saber quanto algo aumentou ou diminuiu, use <strong>(valor final − valor inicial) ÷ valor inicial × 100</strong>. De 80 para 100, a variação é de (100 − 80) ÷ 80 × 100 = <strong>+25%</strong>.</p><p>Atenção: um desconto de 20% seguido de um aumento de 20% não volta ao preço original, porque cada porcentagem incide sobre uma base diferente.</p>'),
  ('Como usar a calculadora', '<ol><li>Escolha o tipo de cálculo.</li><li>Preencha os dois campos (os nomes mudam conforme o cálculo).</li><li>O resultado aparece na hora.</li></ol>'),
 ],
 faq=[
  ('Como calcular porcentagem de um valor?', 'Divida a porcentagem por 100 e multiplique pelo valor. Exemplo: 15% de 200 = 15 ÷ 100 × 200 = 30.'),
  ('Como calcular desconto de porcentagem?', 'Multiplique o preço por (1 − desconto ÷ 100). Um produto de R$ 150 com 20% de desconto custa 150 × 0,80 = R$ 120.'),
  ('Como calcular o aumento percentual?', 'Divida a diferença entre o valor final e o inicial pelo valor inicial e multiplique por 100. De 80 para 100, o aumento é de 25%.'),
  ('Como saber quantos por cento um número é de outro?', 'Divida o primeiro pelo segundo e multiplique por 100. Exemplo: 30 é 15% de 200, pois 30 ÷ 200 × 100 = 15.'),
 ],
 rel=['regra-de-tres', 'juros-simples', 'juros-compostos'],
)

P['regra-de-tres'] = dict(
 h1='Calculadora de Regra de Três',
 lead='Resolva regra de três simples, direta ou inversa, preenchendo apenas três valores.',
 meta='Calculadora de regra de três simples, direta e inversa. Preencha três valores e veja o resultado na hora. Grátis e sem cadastro.',
 campos=[S('tipo', 'Tipo de proporção', [('direta', 'Direta (as grandezas crescem juntas)'), ('inversa', 'Inversa (uma cresce, a outra diminui)')]),
         F('a', 'A', '3', min_=''), F('b', 'B', '18', min_=''), F('c', 'C', '5', min_='')],
 secoes=[
  ('Como funciona a regra de três', '<p>A regra de três descobre um valor desconhecido a partir de uma relação conhecida entre duas grandezas. Monta-se assim: <strong>A está para B, assim como C está para X</strong>.</p><ul><li><strong>Direta:</strong> X = B × C ÷ A</li><li><strong>Inversa:</strong> X = A × B ÷ C</li></ul>'),
  ('Exemplo de regra de três direta', '<p>Se <strong>3 kg</strong> custam <strong>R$ 18</strong>, quanto custam <strong>5 kg</strong>? X = 18 × 5 ÷ 3 = <strong>R$ 30</strong>. Quanto mais quilos, maior o preço: grandezas diretamente proporcionais.</p>'),
  ('Exemplo de regra de três inversa', '<p>Se <strong>4 pedreiros</strong> terminam uma obra em <strong>6 dias</strong>, em quantos dias <strong>8 pedreiros</strong> terminam? X = 4 × 6 ÷ 8 = <strong>3 dias</strong>. Mais pessoas, menos tempo: grandezas inversamente proporcionais.</p>'),
  ('Como usar a calculadora', '<ol><li>Escolha entre direta e inversa.</li><li>Preencha A, B e C na ordem da sua pergunta.</li><li>O valor de X aparece com o cálculo usado.</li></ol><p>Para saber se é direta ou inversa, pergunte: se uma grandeza aumenta, a outra também aumenta (direta) ou diminui (inversa)?</p>'),
 ],
 faq=[
  ('Como fazer regra de três simples?', 'Monte a proporção A está para B, assim como C está para X. Na regra direta, X = B × C ÷ A.'),
  ('Qual a diferença entre regra de três direta e inversa?', 'Na direta, as grandezas crescem juntas (mais produto, mais preço). Na inversa, uma cresce e a outra diminui (mais pessoas, menos dias).'),
  ('Como calcular regra de três inversa?', 'Multiplique A por B e divida por C: X = A × B ÷ C. Se 4 pessoas fazem um serviço em 6 dias, 8 pessoas fazem em 3 dias.'),
  ('Regra de três serve para calcular porcentagem?', 'Sim. Basta tratar 100% como o valor total. Se 200 é 100%, quanto é 30? X = 30 × 100 ÷ 200 = 15%.'),
 ],
 rel=['porcentagem', 'alcool-gasolina', 'juros-simples'],
)

P['alcool-gasolina'] = dict(
 h1='Álcool ou Gasolina? Calculadora para saber qual compensa',
 lead='Digite o preço do litro do álcool e da gasolina e veja qual combustível compensa pela regra dos 70%.',
 meta='Álcool ou gasolina: qual compensa? Informe os preços e veja pela regra dos 70%, com o custo por km. Calculadora grátis, sem cadastro.',
 campos=[F('alcool', 'Preço do litro do álcool (R$)', '3.99'), F('gasolina', 'Preço do litro da gasolina (R$)', '5.89'),
         F('kmAlcool', 'Autonomia com álcool (km/l, opcional)', ''), F('kmGasolina', 'Autonomia com gasolina (km/l, opcional)', '')],
 secoes=[
  ('A regra dos 70%', '<p>Para carros flex, a regra mais usada é comparar os preços: se o litro do álcool custa <strong>até 70%</strong> do litro da gasolina, o álcool compensa. Acima disso, a gasolina costuma sair mais barata por quilômetro rodado.</p><p>A regra existe porque o álcool rende menos quilômetros por litro, em geral algo próximo de 70% do rendimento da gasolina.</p>'),
  ('Como calcular', '<p><strong>Razão = preço do álcool ÷ preço da gasolina.</strong> Se o resultado for 0,70 ou menos (70%), abasteça com álcool.</p><p>Exemplo: álcool a R$ 3,99 e gasolina a R$ 5,89. 3,99 ÷ 5,89 = 0,677, ou seja, <strong>67,7%</strong>. Como está abaixo de 70%, o álcool compensa.</p>'),
  ('Para um resultado mais preciso', '<p>A regra dos 70% é uma média. Seu carro pode render mais ou menos com álcool. Por isso a calculadora aceita a <strong>autonomia (km por litro)</strong> de cada combustível e mostra o <strong>custo por quilômetro</strong>. O combustível de menor custo por km é o que compensa.</p><p>Você descobre a autonomia anotando os quilômetros rodados e os litros abastecidos com o tanque cheio.</p>'),
  ('Como usar', '<ol><li>Digite os preços por litro vistos na bomba.</li><li>Se souber o rendimento do carro, informe a autonomia de cada combustível.</li><li>Veja qual compensa e o custo por km.</li></ol>'),
 ],
 faq=[
  ('Como saber se compensa abastecer com álcool ou gasolina?', 'Divida o preço do álcool pelo da gasolina. Se o resultado for 70% ou menos, o álcool compensa. Acima disso, a gasolina tende a ser mais vantajosa.'),
  ('O que é a regra dos 70%?', 'É uma regra prática para carros flex: o álcool rende em média cerca de 70% do que a gasolina rende, então só compensa se custar até 70% do preço dela.'),
  ('A regra dos 70% vale para todos os carros?', 'É uma média. Alguns carros rendem mais ou menos com álcool. Para precisão, compare o custo por quilômetro usando a autonomia real do seu carro.'),
  ('Álcool a R$ 3,99 e gasolina a R$ 5,89: qual compensa?', 'O álcool custa cerca de 67,7% da gasolina, abaixo de 70%, então compensa abastecer com álcool.'),
 ],
 rel=['porcentagem', 'regra-de-tres', 'reserva'],
)

P['reserva'] = dict(
 h1='Calculadora de Reserva de Emergência',
 lead='Descubra quanto você precisa guardar para ficar protegido de imprevistos e em quanto tempo chega lá.',
 meta='Calculadora de reserva de emergência: veja quanto guardar com base nos seus gastos e em quanto tempo você chega lá. Grátis, sem cadastro.',
 campos=[F('gastos', 'Gastos essenciais por mês (R$)', '3000'), F('meses', 'Meses de cobertura', '6', step='any'), F('guardado', 'Já guardado (R$)', '0'), F('aporte', 'Quanto consegue guardar por mês (R$, opcional)', '500')],
 secoes=[
  ('O que é a reserva de emergência?', '<p>É um dinheiro separado para imprevistos, como perda de renda, problema de saúde ou conserto urgente, para que você não precise recorrer a dívidas caras. O valor é medido em <strong>meses dos seus gastos essenciais</strong>.</p>'),
  ('Quantos meses guardar?', '<p>Uma referência comum é de <strong>3 a 6 meses</strong> de gastos essenciais para quem tem renda estável, e de <strong>6 a 12 meses</strong> para quem tem renda variável ou é autônomo. Não é regra fixa: depende da sua realidade, de quantas pessoas dependem da sua renda e da estabilidade do seu trabalho.</p><p>Considere só os gastos essenciais: moradia, alimentação, contas, transporte, saúde e parcelas obrigatórias.</p>'),
  ('Como calcular', '<p><strong>Reserva ideal = gastos essenciais mensais × meses de cobertura.</strong></p><p>Exemplo: com gastos essenciais de R$ 3.000 por mês e meta de 6 meses, a reserva é de <strong>R$ 18.000</strong>. Guardando R$ 500 por mês, sem contar rendimento, você leva <strong>36 meses</strong> para completar.</p>'),
  ('Como usar a calculadora', '<ol><li>Informe seus <strong>gastos essenciais</strong> por mês.</li><li>Escolha quantos <strong>meses de cobertura</strong> quer.</li><li>Informe quanto <strong>já tem guardado</strong> e quanto consegue guardar por mês.</li><li>Veja a meta, o que falta e o tempo para completar.</li></ol><p>Para saber seus gastos reais e quanto sobra no mês, o <a href="' + PLAY + '" rel="noopener" data-rastrear="calc-reserva-texto-play">Victorino Finanças</a> ajuda a lançar cada gasto em 2 toques.</p>'),
 ],
 faq=[
  ('Quanto devo ter de reserva de emergência?', 'Uma referência comum é de 3 a 6 meses de gastos essenciais para renda estável e de 6 a 12 meses para renda variável. O valor ideal depende da sua situação.'),
  ('Como calcular a reserva de emergência?', 'Multiplique seus gastos essenciais mensais pelo número de meses de cobertura. Com R$ 3.000 por mês e 6 meses, a reserva é de R$ 18.000.'),
  ('O que entra nos gastos essenciais?', 'Moradia, alimentação, contas básicas, transporte, saúde e parcelas obrigatórias. Lazer e gastos que podem ser cortados em uma emergência ficam de fora.'),
  ('Em quanto tempo consigo montar a reserva?', 'Divida o que falta pelo valor guardado por mês. Faltando R$ 18.000 e guardando R$ 500 por mês, leva 36 meses, sem contar rendimento.'),
 ],
 rel=['quanto-guardar', 'juros-compostos', 'porcentagem'],
)



P['valor-livre'] = dict(
 h1='Quanto posso gastar por dia?',
 lead='Descubra quanto sobra para gastar por dia até o fim do mês. É o Método Valor Livre: renda, menos o que já está comprometido, dividido pelos dias que faltam.',
 meta='Calculadora de quanto posso gastar por dia: informe renda, contas fixas e o que já gastou e veja seu Valor Livre diário. Grátis, sem cadastro.',
 campos=[F('renda', 'Renda do mês (R$)', '5000'), F('fixas', 'Contas fixas do mês (R$)', '2200'), F('guardar', 'Quanto quer guardar (R$)', '500'), F('gasto', 'Já gasto no mês, fora as fixas (R$)', '600'), F('dias', 'Dias que faltam no mês (contando hoje)', '20', step='1', mode='numeric')],
 secoes=[
  ('O que é o Valor Livre?', '<p>Valor Livre é o dinheiro que <strong>realmente pode ser gasto</strong> no mês, depois de separar as contas fixas e o que você quer guardar. Dividido pelos dias que faltam, vira o valor que você pode gastar <strong>por dia</strong> sem estourar o orçamento. É o método que o app Victorino Finanças usa para mostrar, todo dia, quanto você pode gastar hoje.</p>'),
  ('Como calcular', '<p><strong>Valor Livre por dia = (renda − contas fixas − quanto quer guardar − o que já gastou) ÷ dias que faltam.</strong></p><p>Exemplo: renda de R$ 5.000, fixas de R$ 2.200, guardar R$ 500 e R$ 600 já gastos. Sobram 5.000 − 2.200 − 500 − 600 = <strong>R$ 1.700</strong>. Com 20 dias pela frente, são 1.700 ÷ 20 = <strong>R$ 85 por dia</strong>.</p>'),
  ('Como usar a calculadora', '<ol><li>Informe sua <strong>renda do mês</strong> e as <strong>contas fixas</strong> (aluguel, parcelas, contas de casa).</li><li>Diga <strong>quanto quer guardar</strong> e o que <strong>já gastou</strong> fora das fixas.</li><li>Informe os <strong>dias que faltam</strong> no mês.</li><li>Veja quanto pode gastar por dia. Se der negativo, o mês já está estourado e vale cortar gastos.</li></ol><p>No <a href="' + PLAY + '" rel="noopener" data-rastrear="calc-valorlivre-texto-play">Victorino Finanças</a> esse número se atualiza sozinho a cada gasto lançado, em 2 toques ou por voz.</p>'),
 ],
 faq=[
  ('Como saber quanto posso gastar por dia?', 'Subtraia da renda as contas fixas, o valor que quer guardar e o que já gastou, e divida o resultado pelos dias que faltam no mês. Com R$ 1.700 sobrando e 20 dias, são R$ 85 por dia.'),
  ('O que é o Método Valor Livre?', 'É um jeito de organizar o dinheiro olhando para o que sobra por dia, e não para uma planilha cheia de categorias. O app Victorino Finanças calcula esse valor automaticamente.'),
  ('E se o resultado der negativo?', 'Significa que o que já foi gasto mais o que está comprometido passou da renda do mês. Revise os gastos variáveis e reduza ou adie despesas até o próximo mês.'),
  ('Preciso contar o que quero guardar?', 'Sim. Separar a meta de poupança antes de gastar evita que ela vire "o que sobrou", que quase sempre é zero.'),
 ],
 rel=['reserva', 'regra-50-30-20', 'salario-liquido'],
)

P['regra-50-30-20'] = dict(
 h1='Calculadora da Regra 50/30/20',
 lead='Divida sua renda líquida em 50% para necessidades, 30% para desejos e 20% para poupança e dívidas.',
 meta='Calculadora da regra 50/30/20: informe sua renda líquida e veja quanto vai para necessidades, desejos e poupança. Grátis, sem cadastro.',
 campos=[F('renda', 'Renda líquida do mês (R$)', '4000')],
 secoes=[
  ('O que é a regra 50/30/20?', '<p>É uma referência simples de orçamento: <strong>50%</strong> da renda líquida para <strong>necessidades</strong> (moradia, comida, transporte, saúde, contas), <strong>30%</strong> para <strong>desejos</strong> (lazer, assinaturas, restaurantes) e <strong>20%</strong> para <strong>poupança, investimentos e quitação de dívidas</strong>.</p><p>Não é lei: serve de ponto de partida. Quem tem aluguel pesado ou renda baixa muitas vezes passa de 50% em necessidades e precisa ajustar.</p>'),
  ('Exemplo', '<p>Com renda líquida de <strong>R$ 4.000</strong>: necessidades R$ 2.000, desejos R$ 1.200 e poupança R$ 800.</p>'),
  ('Como usar a calculadora', '<ol><li>Digite sua <strong>renda líquida</strong> (o que cai na conta).</li><li>Veja o valor de cada grupo.</li><li>Compare com seus gastos reais e ajuste onde estiver passando.</li></ol><p>Para saber o que você realmente gasta em cada grupo, o <a href="' + PLAY + '" rel="noopener" data-rastrear="calc-r503020-texto-play">Victorino Finanças</a> organiza seus gastos por categoria.</p>'),
 ],
 faq=[
  ('O que é a regra 50/30/20?', 'É uma divisão da renda líquida em 50% para necessidades, 30% para desejos e 20% para poupança e dívidas.'),
  ('A regra 50/30/20 serve para todo mundo?', 'É uma referência, não uma regra rígida. Com renda baixa ou custo de moradia alto, as necessidades podem passar de 50% e as proporções precisam ser adaptadas.'),
  ('Uso a renda bruta ou a líquida?', 'A líquida: o valor que realmente cai na sua conta depois de impostos e descontos.'),
  ('Dívidas entram em qual grupo?', 'A parcela mínima obrigatória entra em necessidades. O que você paga a mais para quitar mais rápido entra nos 20%.'),
 ],
 rel=['valor-livre', 'reserva', 'salario-liquido'],
)

P['desconto'] = dict(
 h1='Calculadora de Desconto',
 lead='Informe o preço e o percentual de desconto e veja o preço final e quanto você economiza.',
 meta='Calculadora de desconto online: veja o preço final e a economia com qualquer porcentagem de desconto. Grátis, sem cadastro.',
 campos=[F('preco', 'Preço original (R$)', '250'), F('desc', 'Desconto (%)', '15')],
 secoes=[
  ('Como calcular um desconto', '<p><strong>Preço final = preço original × (1 − desconto ÷ 100).</strong> A economia é o preço original menos o final.</p><p>Exemplo: um produto de R$ 250 com 15% de desconto custa 250 × 0,85 = <strong>R$ 212,50</strong>, e você economiza <strong>R$ 37,50</strong>.</p>'),
  ('Como usar a calculadora', '<ol><li>Digite o <strong>preço original</strong>.</li><li>Informe o <strong>percentual de desconto</strong>.</li><li>Veja o preço final e a economia.</li></ol><p>Antes de comprar, veja se o valor cabe no seu dia: a calculadora <a href="/quanto-posso-gastar-por-dia/">Quanto posso gastar por dia</a> ajuda.</p>'),
  ('Cuidado com descontos', '<ul><li>Desconto grande sobre preço inflado não é economia.</li><li>Parcelar sem juros não é o mesmo que ter o desconto à vista: compare.</li><li>Só é economia se você já ia comprar aquilo.</li></ul>'),
 ],
 faq=[
  ('Como calcular desconto de 10%?', 'Multiplique o preço por 0,90. Para R$ 200, o preço final é R$ 180 e a economia é R$ 20.'),
  ('Como calcular o preço final com desconto?', 'Preço final = preço original × (1 − desconto ÷ 100). Com R$ 250 e 15%, o preço final é R$ 212,50.'),
  ('Como descobrir a porcentagem de desconto?', 'Divida a diferença entre o preço original e o final pelo original e multiplique por 100. De R$ 250 para R$ 212,50, o desconto é 15%.'),
 ],
 rel=['porcentagem', 'valor-livre', 'regra-de-tres'],
)

# ---------- salário líquido (tabelas 2026: CONFERIR na fonte oficial) ----------
INSS_FAIXAS = [(1621.00, .075), (2902.84, .09), (4354.27, .12), (8475.55, .14)]
IRRF_TAB = [(2428.80, 0, 0), (2826.65, .075, 182.16), (3751.05, .15, 394.16), (4664.68, .225, 675.49), (float('inf'), .275, 908.73)]
def inss_calc(b):
    t, ant = 0, 0
    for lim, al in INSS_FAIXAS:
        if b > ant:
            t += (min(b, lim) - ant) * al
        ant = lim
    return t
def liquido_calc(b, dep=0, outros=0):
    inss = inss_calc(b)
    ded = max(inss + dep * 189.59, 564.80)
    base = max(b - ded, 0)
    imp = 0
    for lim, al, par in IRRF_TAB:
        if base <= lim:
            imp = max(base * al - par, 0); break
    if b <= 5000: imp = 0
    elif b <= 7350: imp = max(imp - (978.62 - 0.133145 * b), 0)
    return inss, imp, b - inss - imp - outros
i3, r3, l3 = liquido_calc(3000)
i5, r5, l5 = liquido_calc(5000)
i6, r6, l6 = liquido_calc(6500)
i8, r8, l8 = liquido_calc(8000)

P['salario-liquido'] = dict(
 h1='Calculadora de Salário Líquido 2026',
 lead='Estime quanto cai na sua conta depois do INSS e do Imposto de Renda retido na fonte. Resultado na hora, sem cadastro.',
 meta='Calculadora de salário líquido 2026: informe o bruto e veja o desconto de INSS, IRRF e quanto sobra. Estimativa grátis, sem cadastro.',
 campos=[F('bruto', 'Salário bruto mensal (R$)', '5000'), F('dependentes', 'Dependentes (IR)', '0', step='1', mode='numeric'), F('outros', 'Outros descontos (R$, opcional)', '0')],
 secoes=[
  ('Como funciona o salário líquido', '<p>O <strong>salário líquido</strong> é o valor que sobra depois dos descontos obrigatórios sobre o salário bruto. Os principais, para quem trabalha com carteira assinada (CLT), são o <strong>INSS</strong> (contribuição previdenciária) e o <strong>Imposto de Renda Retido na Fonte (IRRF)</strong>. Também podem existir descontos como vale-transporte, plano de saúde e pensão, que você informa no campo "outros descontos".</p>'),
  ('Como o INSS é calculado', '<p>O INSS é <strong>progressivo</strong>: cada alíquota incide só sobre a parte do salário dentro da faixa. Nas tabelas usadas por esta calculadora (2026): 7,5% até R$ 1.621,00; 9% até R$ 2.902,84; 12% até R$ 4.354,27; e 14% até o teto de R$ 8.475,55. Acima do teto, o desconto não aumenta.</p>'),
  ('Como o Imposto de Renda é calculado', '<p>O IRRF usa a base de cálculo (salário bruto menos INSS, dependentes e outras deduções legais, ou o desconto simplificado, o que for mais vantajoso) e a tabela progressiva mensal. Pela regra de 2026 da Lei 15.270/2025, quem recebe até R$ 5.000 por mês tem o imposto zerado na fonte, e entre R$ 5.000,01 e R$ 7.350 há um desconto adicional que diminui conforme o salário sobe. Acima de R$ 7.350, vale a tabela progressiva normal.</p>'),
  ('Exemplos', f'<ul><li><strong>Salário bruto de R$ 3.000,00:</strong> INSS de {brl(i3)}, IRRF de {brl(r3)}, líquido de <strong>{brl(l3)}</strong>.</li><li><strong>Bruto de R$ 5.000,00:</strong> INSS de {brl(i5)}, IRRF zerado, líquido de <strong>{brl(l5)}</strong>.</li><li><strong>Bruto de R$ 6.500,00:</strong> INSS de {brl(i6)}, IRRF de {brl(r6)}, líquido de <strong>{brl(l6)}</strong>.</li><li><strong>Bruto de R$ 8.000,00:</strong> INSS de {brl(i8)}, IRRF de {brl(r8)}, líquido de <strong>{brl(l8)}</strong>.</li></ul>'),
  ('Importante: é uma estimativa', '<p>As tabelas de INSS e IRRF mudam com frequência. Esta calculadora é uma <strong>estimativa</strong> para planejamento e não substitui o holerite nem o cálculo do seu RH ou contador. Confira os valores e as regras vigentes na Receita Federal e no site da Previdência Social. Não considera 13º, férias, horas extras, adicionais e outras particularidades.</p><p>Saber quanto realmente cai na conta é o primeiro passo para organizar o mês. Veja também <a href="/quanto-guardar-para-juntar-100-mil/">quanto guardar para juntar R$ 100 mil</a> e a <a href="/calculadora-reserva-de-emergencia/">reserva de emergência</a>.</p>'),
 ],
 faq=[
  ('Como calcular o salário líquido?', 'Subtraia do salário bruto o INSS, o IRRF e outros descontos (vale-transporte, plano de saúde, pensão). O INSS é progressivo por faixas e o IRRF depende da base de cálculo e da tabela vigente.'),
  ('Quanto é o desconto do INSS em 2026?', 'O INSS é progressivo: 7,5% até R$ 1.621,00, 9% até R$ 2.902,84, 12% até R$ 4.354,27 e 14% até o teto de R$ 8.475,55. A contribuição máxima mensal é de cerca de R$ 988,09.'),
  ('Quem ganha até R$ 5.000 paga Imposto de Renda na fonte?', 'Pela regra de 2026 (Lei 15.270/2025), quem recebe até R$ 5.000 por mês tem o IRRF zerado na fonte. Entre R$ 5.000,01 e R$ 7.350 há redução parcial. Confira sempre as regras vigentes na Receita Federal.'),
  ('Esta calculadora substitui o holerite?', 'Não. É uma estimativa. O valor oficial é o do holerite, que pode incluir outros descontos e proventos.'),
 ],
 rel=['reserva', 'cem-mil', 'porcentagem'],
)

P['cem-mil'] = dict(
 h1='Quanto Guardar por Mês para Juntar R$ 100 Mil',
 lead='Escolha o prazo e a taxa e veja quanto guardar por mês para chegar a R$ 100 mil. A meta já vem preenchida, mas você pode mudar.',
 meta='Quanto guardar por mês para juntar R$ 100 mil? Simule prazo e taxa e veja o aporte mensal. Calculadora grátis, sem cadastro.',
 campos=[F('meta', 'Meta (R$)', '100000'), F('inicial', 'Valor que você já tem (R$)', '0'), F('taxa', 'Taxa de juros anual (%)', '10'), F('anos', 'Prazo (anos)', '10')],
 secoes=[
  ('Quanto guardar por mês para juntar R$ 100 mil?', f'<p>Depende do prazo e da taxa. Em uma simulação com <strong>10% ao ano</strong> e <strong>10 anos</strong>, é preciso guardar cerca de <strong>{brl(guardar)} por mês</strong>. Sem nenhum rendimento (guardando só o dinheiro), seriam <strong>R$ 833,33 por mês</strong> pelos mesmos 10 anos.</p>'),
  ('Quanto guardar por prazo (simulação a 10% ao ano)', '<ul>' + ''.join(f'<li><strong>{a} anos:</strong> cerca de {brl(100000 / (((1 + im) ** (a*12) - 1) / im * (1 + im)))} por mês</li>' for a in (3, 5, 10, 15, 20)) + '</ul><p>Quanto maior o prazo, menor o valor mensal, porque os juros compostos trabalham por mais tempo. Os valores são simulações e não garantem rendimento.</p>'),
  ('Como o cálculo é feito', '<p>A taxa anual vira taxa mensal equivalente: (1 + taxa anual)^(1/12) − 1. Depois, a calculadora descobre o aporte mensal que, somado aos juros, chega à meta no prazo. Os aportes são considerados no início de cada mês, o mesmo critério da <a href="/calculadora-juros-compostos/">calculadora de juros compostos</a>.</p>'),
  ('Como usar', '<ol><li>Mantenha a meta em R$ 100.000 ou ajuste.</li><li>Se já tem dinheiro guardado, informe em "valor que você já tem".</li><li>Escolha uma taxa conservadora e o prazo em anos.</li><li>Veja o aporte mensal necessário e teste outros cenários.</li></ol><p>Para outras metas e uma explicação mais completa, veja a <a href="/calculadora-quanto-guardar-por-mes/">calculadora de quanto guardar por mês</a>.</p>'),
  ('Antes de definir o aporte', '<p>Um aporte só se sustenta se cabe no seu mês. Antes de se comprometer com um valor, saiba quanto sobra depois das contas fixas e dos gastos do dia a dia, e monte a <a href="/calculadora-reserva-de-emergencia/">reserva de emergência</a>, para não precisar resgatar a meta no primeiro imprevisto.</p>'),
 ],
 faq=[
  ('Quanto preciso guardar por mês para juntar R$ 100 mil?', f'Em uma simulação com 10% ao ano por 10 anos, cerca de {brl(guardar)} por mês. Sem rendimento, seriam R$ 833,33 por mês no mesmo prazo. Os juros não são garantidos.'),
  ('Em quanto tempo junto R$ 100 mil guardando R$ 1.000 por mês?', 'Sem rendimento, em 100 meses (cerca de 8 anos e 4 meses). Com uma taxa simulada de 10% ao ano, em 74 meses (cerca de 6 anos e 2 meses), mas a taxa real pode ser diferente.'),
  ('Vale a pena guardar R$ 100 mil só na poupança?', 'Depende do rendimento de cada produto e do seu perfil. Compare as taxas vigentes, considere impostos e inflação e, se precisar, busque orientação de um profissional. A calculadora não recomenda investimentos.'),
  ('Como juntar R$ 100 mil mais rápido?', 'Aumentando o aporte mensal, estendendo o prazo ou aproveitando melhor o rendimento. O primeiro passo é saber quanto sobra no mês para guardar sem se apertar.'),
 ],
 rel=['quanto-guardar', 'juros-compostos', 'reserva'],
)

# ---------- HTML ----------
def svg_icon(k, size=24):
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICON[k]}</svg>'

def esc(s):
    return s.replace('&', '&amp;').replace('"', '&quot;')

def head(title, desc, path, extra_ld, ogimg=True):
    url = SITE + path
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#f5f8ee">
<meta name="color-scheme" content="light">
<link rel="icon" type="image/png" sizes="32x32" href="/img/favicon-32.png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="Victorino Finanças">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/img/compartilhar.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{SITE}/img/compartilhar.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/css/calculadora.css?v=20261215">
<script type="application/ld+json">
{json.dumps(extra_ld, ensure_ascii=False, indent=1)}
</script>
</head>
'''

ORG = {"@type": "Organization", "@id": SITE + "/#org", "name": "Victorino Finanças", "legalName": "Victorino Eng", "url": SITE + "/", "logo": SITE + "/img/icone.png"}

def topo():
    return f'''<body{{BODY}}>
<header class="top"><div class="w">
<a class="brand" href="/"><img src="/img/icone.png" width="32" height="32" alt="Logo do app Victorino Finanças"><span>Victorino Finanças</span></a>
<nav class="topnav" aria-label="Principal"><a href="/calculadoras/">Calculadoras</a><a href="/blog/">Blog</a><a class="btn sec" href="{PLAY}" rel="noopener" data-rastrear="{{PFX}}-googleplay">Baixar na Google Play</a></nav>
</div></header>
<main class="w">
'''

def cta(pfx, titulo, texto):
    return f'''<section class="card cta">
<h2 style="margin-top:0">{titulo}</h2>
<p>{texto}</p>
<a class="btn" href="{PLAY}" rel="noopener" data-rastrear="{pfx}-googleplay">Baixar na Google Play</a>
</section>
'''

def fim():
    return '''</main>
<footer><div class="w"><p><b>Victorino Finanças</b> · Victorino Eng · Serra, ES</p><p><a href="/calculadoras/">Calculadoras</a> · <a href="/blog/">Blog</a> · <a href="/privacidade.html">Privacidade</a> · <a href="/termos.html">Termos de uso</a> · <a href="/excluir-conta.html">Excluir conta</a></p><p><a href="https://wa.me/5527992692229" rel="noopener" data-rastrear="rodape-whatsapp">WhatsApp (27) 99269-2229</a> · <a href="https://www.instagram.com/victorino.eng/" rel="noopener">Instagram @victorino.eng</a></p><p>© Victorino Finanças. Conteúdo educativo, não é recomendação de investimento. As simulações não garantem resultado.</p></div></footer>
<script src="/js/calculadoras.js?v=20261215" defer></script>
<script src="/js/baixar-app.js?v=20261215" defer></script>
<script src="/js/rastreio.js" defer></script>
<script src="/js/medicao.js" defer></script>
</body>
</html>
'''

def related(keys):
    lis = ''.join(f'<li><a href="/{BYKEY[k]["slug"]}/">{BYKEY[k]["nome"]}</a></li>' for k in keys)
    todas = ''.join(f'<li><a href="/{c["slug"]}/">{c["curto"]}</a></li>' for c in CALCS)
    return f'<section><h2>Veja também</h2><ul>{lis}</ul><p><a href="/calculadoras/">Ver todas as calculadoras</a> · <a href="/blog/">Blog de educação financeira</a> · <a href="/">App Victorino Finanças</a></p></section>'

def field_html(f):
    if f['t'] == 'sel':
        o = ''.join(f'<option value="{v}">{t}</option>' for v, t in f['opts'])
        return f'<div><label for="{f["id"]}">{f["label"]}</label><select id="{f["id"]}">{o}</select></div>'
    lid = f.get('lid')
    lab = f'<label for="{f["id"]}"' + (f' id="{lid}"' if lid else '') + f'>{f["label"]}</label>'
    mn = f' min="{f["min"]}"' if f['min'] != '' else ''
    return f'<div>{lab}<input id="{f["id"]}" type="number" inputmode="{f["mode"]}"{mn} step="{f["step"]}" value="{f["value"]}"></div>'

def page(c):
    k = c['key']
    d = P[k]
    pfx = 'calc-' + PFXMAP[k]
    title = TITLE[k] + ' | Victorino Finanças'
    assert len(title) <= 60, (title, len(title))
    assert len(d['meta']) <= 155, (k, len(d['meta']))
    path = '/' + c['slug']
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebApplication", "name": c['nome'], "url": SITE + path, "applicationCategory": "FinanceApplication", "operatingSystem": "Qualquer navegador", "inLanguage": "pt-BR", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "BRL"}, "description": d['meta'], "publisher": {"@id": SITE + "/#org"}},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in d['faq']]},
        ORG,
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Início", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Calculadoras", "item": SITE + "/calculadoras/"},
            {"@type": "ListItem", "position": 3, "name": c['nome'], "item": SITE + path}]}]}
    h = head(title, d['meta'], path, ld)
    h += topo().replace('{BODY}', f' data-calc="{c.get("engine", k)}"').replace('{PFX}', pfx)
    h += f'<nav class="bc" aria-label="Você está em"><a href="/">Início</a> › <a href="/calculadoras/">Calculadoras</a> › {c["nome"]}</nav>\n'
    h += f'<h1>{d["h1"]}</h1>\n<p class="lead">{d["lead"]}</p>\n'
    h += '<section class="card" aria-labelledby="h-sim"><h2 id="h-sim" class="sr">Calculadora</h2>\n<form id="form" novalidate>\n<div class="grid">\n'
    h += '\n'.join(field_html(f) for f in d['campos'])
    h += f'\n</div>\n<div class="row"><button class="btn" type="button" id="calcular" data-rastrear="{pfx}-calcular">Calcular</button><button class="btn sec" type="button" id="compartilhar" data-rastrear="{pfx}-compartilhar">Compartilhar no WhatsApp</button></div>\n</form>\n</section>\n'
    h += '<section class="card" aria-live="polite" aria-labelledby="h-res"><h2 id="h-res" style="margin-top:0">Resultado</h2><div id="res"></div>\n<p class="aviso">Simulação para fins educativos, sem garantia de resultado nem recomendação financeira.</p></section>\n'
    h += cta(pfx, 'Controle seu dinheiro todo dia', 'No Victorino Finanças você lança um gasto em 2 toques e vê quanto pode gastar hoje, sem planilha. Teste 7 dias grátis, sem cartão.')
    h += '<article>\n' + '\n'.join(f'<h2>{t}</h2>\n{b}' for t, b in d['secoes']) + '\n</article>\n'
    h += '<section aria-labelledby="h-faq"><h2 id="h-faq">Perguntas frequentes</h2>\n' + '\n'.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in d['faq']) + '\n</section>\n'
    h += cta(pfx, 'Saiba quanto sobra no seu mês', 'O Victorino Finanças é um app de controle financeiro pessoal: lance gastos em 2 toques ou por comando de voz, veja quanto pode gastar por dia e acompanhe suas contas fixas no calendário. 7 dias grátis, sem cartão.')
    h += related(d['rel'])
    h += fim()
    os.makedirs(f'{ROOT}/{c["slug"]}', exist_ok=True)
    open(f'{ROOT}/{c["slug"]}/index.html', 'w').write(h)
    words = len(re.sub('<[^>]+>', ' ', ''.join(b for _, b in d['secoes']) + ''.join(a for _, a in d['faq'])).split())
    print(k, len(title), len(d['meta']), words, 'palavras')

for c in CALCS:
    if c['key'] != 'juros-compostos':
        page(c)

# ---------- hub ----------
def hub():
    title = 'Calculadoras Financeiras Grátis Online | Victorino Finanças'
    assert len(title) <= 60, len(title)
    desc = 'Calculadoras financeiras grátis: juros compostos, juros simples, financiamento Price e SAC, porcentagem, regra de três e mais. Sem cadastro.'
    assert len(desc) <= 155, len(desc)
    faq = [
     ('As calculadoras do Victorino Finanças são gratuitas?', 'Sim. Todas as calculadoras são gratuitas, funcionam direto no navegador e não pedem cadastro.'),
     ('Os resultados das calculadoras são garantidos?', 'Não. São simulações para fins educativos. Taxas, impostos, tarifas e inflação mudam o resultado real, e rendimento passado ou simulado não garante rendimento futuro.'),
     ('Quais calculadoras estão disponíveis?', 'Juros compostos, juros simples, conversor de taxa anual e mensal, quanto guardar por mês, financiamento pela Tabela Price e pelo SAC, porcentagem, desconto, regra de três, álcool ou gasolina, salário líquido, reserva de emergência, regra 50/30/20 e quanto posso gastar por dia.'),
    ]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": "Calculadoras Financeiras", "url": SITE + "/calculadoras/", "inLanguage": "pt-BR", "description": desc, "publisher": {"@id": SITE + "/#org"}},
        {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": n + 1, "name": c['nome'], "url": SITE + '/' + c['slug']} for n, c in enumerate(CALCS)]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
        ORG,
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Início", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Calculadoras", "item": SITE + "/calculadoras/"}]}]}
    h = head(title, desc, '/calculadoras/', ld)
    h += topo().replace('{BODY}', '').replace('{PFX}', 'hub')
    h += '<nav class="bc" aria-label="Você está em"><a href="/">Início</a> › Calculadoras</nav>\n'
    h += '<h1>Calculadoras Financeiras Grátis</h1>\n<p class="lead">Simule investimentos, financiamentos e contas do dia a dia. Resultado na hora, no celular ou no computador, sem cadastro.</p>\n'
    grupos = []
    for c in CALCS:
        if c['grupo'] not in grupos:
            grupos.append(c['grupo'])
    for g in grupos:
        h += f'<h2 class="gh">{g}</h2>\n<div class="cards">\n'
        for c in CALCS:
            if c['grupo'] == g:
                hk = 'hub-' + PFXMAP[c['key']]
                h += f'<a class="cc" href="/{c["slug"]}/" data-rastrear="{hk}"><span class="ci">{svg_icon(c["icon"])}</span><b>{c["curto"]}</b><small>{c["desc"]}</small></a>\n'
        h += '</div>\n'
    h += cta('hub', 'Quer controlar seus gastos todo dia?', 'No Victorino Finanças você lança um gasto em 2 toques e vê quanto pode gastar hoje, sem planilha. Teste 7 dias grátis, sem cartão.')
    h += '<article>\n<h2>Para que servem as calculadoras financeiras</h2>\n<p>Calculadoras financeiras ajudam a tomar decisões com números: quanto um investimento pode render, quanto uma parcela vai pesar no orçamento, quanto guardar por mês para chegar a uma meta ou se vale mais abastecer com álcool ou gasolina.</p>\n<p>Aqui você encontra ferramentas para <strong>investimentos e juros</strong> (juros compostos, juros simples, conversão de taxas e meta mensal), <strong>financiamentos</strong> (Tabela Price e SAC) e <strong>contas do dia a dia</strong> (porcentagem, regra de três, combustível e reserva de emergência).</p>\n<p>Todas são simulações educativas. Elas não garantem rendimento e não substituem a orientação de um profissional. Para colocar os números em prática, comece sabendo quanto sobra no seu mês.</p>\n</article>\n'
    h += '<section aria-labelledby="h-faq"><h2 id="h-faq">Perguntas frequentes</h2>\n' + '\n'.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in faq) + '\n</section>\n'
    h += '</main>\n<footer><div class="w"><p><b>Victorino Finanças</b> · Victorino Eng · Serra, ES</p><p><a href="/calculadoras/">Calculadoras</a> · <a href="/blog/">Blog</a> · <a href="/privacidade.html">Privacidade</a> · <a href="/termos.html">Termos de uso</a> · <a href="/excluir-conta.html">Excluir conta</a></p><p><a href="https://wa.me/5527992692229" rel="noopener" data-rastrear="rodape-whatsapp">WhatsApp (27) 99269-2229</a> · <a href="https://www.instagram.com/victorino.eng/" rel="noopener">Instagram @victorino.eng</a></p><p>© Victorino Finanças. Conteúdo educativo, não é recomendação de investimento. As simulações não garantem resultado.</p></div></footer>\n<script src="/js/baixar-app.js?v=20261215" defer></script>\n<script src="/js/rastreio.js" defer></script>\n<script src="/js/medicao.js" defer></script>\n</body>\n</html>\n'
    os.makedirs(f'{ROOT}/calculadoras', exist_ok=True)
    open(f'{ROOT}/calculadoras/index.html', 'w').write(h)
hub()

# ---------- sitemap, llms ----------
urls = [SITE + '/', SITE + '/calculadoras/', SITE + '/blog/'] + [SITE + '/' + c['slug'] for c in CALCS]
open(f'{ROOT}/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{u}</loc><lastmod>{HOJE}</lastmod></url>\n' for u in urls) + '</urlset>\n')
ll = open(f'{ROOT}/llms.txt').read().split('## Páginas principais')[0]
ll += '## Páginas principais\n- [Início](' + SITE + '/): apresentação do app\n- [Blog](' + SITE + '/blog/): artigos de educação financeira e do Método Valor Livre\n- [Calculadoras financeiras](' + SITE + '/calculadoras/): todas as calculadoras gratuitas, sem cadastro\n'
for c in CALCS:
    ll += f'- [{c["nome"]}]({SITE}/{c["slug"]}): {c["desc"]}\n'
ll += '\nTodas as calculadoras são simulações educativas, sem garantia de rendimento.\n'
open(f'{ROOT}/llms.txt', 'w').write(ll)
