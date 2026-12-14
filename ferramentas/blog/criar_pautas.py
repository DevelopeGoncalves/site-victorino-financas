#!/usr/bin/env python3
"""Cria a fila inicial de 60 pautas (2 meses) em pautas.json, uma por dia a partir de 15/12/2026.

Calendário editorial: seg a sex = educação financeira / Método Valor Livre; sábado = bastidor ou
história real; domingo = guia prático com calculadora. Só rode de novo se quiser REFAZER a fila
(isso apaga o status das pautas).
"""
import json, os, re, unicodedata
from datetime import date, timedelta

AQUI = os.path.dirname(os.path.abspath(__file__))


def slugify(t):
    t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-zA-Z0-9]+', '-', t).strip('-').lower()[:70].rstrip('-')


M = 'metodo-valor-livre'
E = 'educacao-financeira'
C = 'calculadoras-e-ferramentas'
H = 'historias-de-quem-usa'
sal, res, pct, jsi, cmp_, tax = 'calculadora-salario-liquido', 'calculadora-reserva-de-emergencia', 'calculadora-de-porcentagem', 'calculadora-juros-simples', 'calculadora-juros-compostos', 'conversor-juros-anual-mensal'
price, sac, guard, cem, rt, alc = 'simulador-financiamento-tabela-price', 'simulador-financiamento-sac', 'calculadora-quanto-guardar-por-mes', 'quanto-guardar-para-juntar-100-mil', 'calculadora-regra-de-tres', 'calculadora-alcool-ou-gasolina'

# (titulo, palavra-chave, intencao de busca, calculadora, categoria)
SEMANA = [
    ('Método Valor Livre: como saber quanto você pode gastar hoje', 'quanto posso gastar por dia', 'informacional: entender o método', sal, M),
    ('Reserva de emergência: quanto guardar e por onde começar', 'reserva de emergência quanto guardar', 'informacional', res, E),
    ('Como sair do vermelho: passo a passo para organizar as dívidas', 'como sair do vermelho', 'solução de problema', tax, E),
    ('Cartão de crédito: como não cair no rotativo', 'cartão de crédito rotativo juros', 'problema', tax, E),
    ('Por que o salário some antes do fim do mês (e como mudar isso)', 'salário acaba antes do fim do mês', 'problema', sal, E),
    ('Como calcular quanto sobra do salário depois das contas fixas', 'quanto sobra do salário', 'informacional', sal, M),
    ('Casal dividindo contas: proporcional à renda ou meio a meio?', 'como dividir contas do casal', 'decisão', pct, E),
    ('MEI: como separar o dinheiro da empresa do pessoal', 'mei separar conta pessoal e empresa', 'problema', pct, E),
    ('Contas fixas: como organizar vencimentos e nunca mais atrasar', 'organizar contas fixas', 'solução', res, E),
    ('Como dividir o orçamento do mês por dia', 'orçamento diário como calcular', 'informacional', pct, M),
    ('Metas financeiras: como definir uma que sai do papel', 'metas financeiras exemplos', 'informacional', cem, E),
    ('Dízimo e ofertas no orçamento: como incluir sem desorganizar o mês', 'dízimo orçamento mensal', 'informacional', pct, E),
    ('Regra 50-30-20: funciona para a realidade brasileira?', 'regra 50 30 20', 'comparação', pct, E),
    ('Gastei mais do que podia hoje: como ajustar o Valor Livre dos próximos dias', 'gastei demais o que fazer', 'problema', pct, M),
    ('Bola de neve ou avalanche: qual método para pagar dívidas', 'bola de neve dívidas', 'decisão', tax, E),
    ('Juros do cartão e do cheque especial: por que a dívida cresce tão rápido', 'juros compostos dívida cartão', 'informacional', cmp_, E),
    ('Financiamento: Tabela Price ou SAC, qual escolher?', 'price ou sac', 'decisão', price, E),
    ('Quanto guardar por mês: como definir um valor realista', 'quanto guardar por mês', 'informacional', guard, E),
    ('Valor Livre para quem tem renda variável', 'controle financeiro renda variável', 'problema', res, M),
    ('Como começar a investir com pouco dinheiro, sem promessa de ganho', 'como começar a investir com pouco', 'informacional', cmp_, E),
    ('Inflação: por que o dinheiro parado perde valor', 'o que é inflação', 'informacional', pct, E),
    ('Como negociar dívidas: roteiro antes de ligar para o banco', 'como negociar dívidas', 'solução', jsi, E),
    ('Parcelar sem juros vale a pena? Faça a conta', 'parcelar sem juros vale a pena', 'decisão', tax, E),
    ('Por que planilha de gastos não funciona (e o que fazer no lugar)', 'planilha de gastos pessoais', 'problema', res, M),
    ('Gastos invisíveis: assinaturas e pequenas compras que pesam no mês', 'gastos pequenos que pesam no orçamento', 'problema', pct, E),
    ('Como se organizar financeiramente pela primeira vez', 'como se organizar financeiramente', 'informacional', sal, E),
    ('Valor Livre para quem recebe quinzenal ou semanal', 'organizar dinheiro salário quinzenal', 'problema', rt, M),
    ('O que fazer com o 13º salário', 'o que fazer com o 13º salário', 'informacional', pct, E),
    ('Despesas de começo de ano: IPVA, IPTU e material escolar sem susto', 'despesas de início de ano planejamento', 'problema', rt, E),
    ('Orçamento familiar: como envolver todo mundo da casa', 'orçamento familiar como fazer', 'solução', res, E),
    ('Como economizar no supermercado sem passar sufoco', 'como economizar no supermercado', 'informacional', pct, E),
    ('Vale a pena quitar o financiamento antes do prazo?', 'amortizar financiamento vale a pena', 'decisão', sac, E),
    ('Como juntar dinheiro para uma viagem em 12 meses', 'como juntar dinheiro para viajar', 'informacional', guard, E),
    ('Controle de gastos em 2 minutos por dia: a rotina mínima', 'controle financeiro pessoal como fazer', 'informacional', res, M),
    ('Como lidar com gastos por impulso', 'gastos por impulso como controlar', 'problema', pct, E),
    ('Primeiro salário: como organizar sem se perder', 'primeiro salário o que fazer', 'informacional', sal, E),
    ('Finanças para freelancer: como organizar o dinheiro que entra irregular', 'finanças para freelancer', 'problema', res, E),
    ('Salário líquido ou bruto: o que olhar antes de aceitar uma vaga', 'salário líquido ou bruto', 'decisão', sal, E),
    ('Quanto custa ter um carro por mês', 'custo mensal de um carro', 'informacional', alc, E),
    ('Como se planejar para o IPVA e o seguro do carro', 'como se planejar para o IPVA', 'problema', guard, E),
    ('Juros simples ou compostos: como saber qual está sendo cobrado', 'juros simples ou compostos como saber', 'informacional', jsi, E),
    ('Como sair do cheque especial', 'como sair do cheque especial', 'problema', tax, E),
    ('Como montar um orçamento do zero em 30 minutos', 'como montar um orçamento mensal', 'solução', pct, E),
    ('Orçamento para quem ganha pouco: por onde começar', 'orçamento para quem ganha pouco', 'solução', sal, E),
]
# tipo "historia" EXIGE um depoimento real em ferramentas/blog/depoimentos/<slug>.txt (nunca inventar)
SABADO = [
    ('Como pensamos o Valor Livre: por que "quanto posso gastar hoje" e não só categorias', 'valor livre como funciona', 'bastidor', sal, M, 'bastidor'),
    ('História real: como um usuário organizou o mês com o Victorino Finanças', 'depoimento app de finanças', 'história real', res, H, 'historia'),
    ('Por que lançar gasto em 2 toques ou por voz: o que a rotina real ensina', 'lançar gasto por voz app', 'bastidor', pct, M, 'bastidor'),
    ('História real: de gastar no escuro a saber o Valor Livre do dia', 'antes e depois controle financeiro', 'história real', sal, H, 'historia'),
    ('Família com login separado: como funciona no Victorino Finanças', 'app de finanças para família', 'bastidor', pct, M, 'bastidor'),
    ('História real: casal que passou a conversar sobre dinheiro com o app', 'casal organizar finanças', 'história real', pct, H, 'historia'),
    ('Importar extrato OFX: passo a passo para não digitar tudo', 'importar extrato ofx', 'bastidor', res, C, 'bastidor'),
    ('O assistente com IA do app: o que ele faz e o que não faz', 'assistente de IA finanças pessoais', 'bastidor', sal, C, 'bastidor'),
]
DOMINGO = [
    ('Guia prático: como usar a calculadora de juros compostos', 'como usar calculadora de juros compostos', 'guia', cmp_, C),
    ('Guia prático: simular financiamento pela Tabela Price e pelo SAC', 'simular financiamento price sac', 'guia', price, C),
    ('Guia prático: calcular o salário líquido', 'como calcular salário líquido', 'guia', sal, C),
    ('Guia prático: quanto guardar por mês para juntar R$ 100 mil', 'juntar 100 mil quanto guardar', 'guia', cem, C),
    ('Guia prático: montar a reserva de emergência em etapas', 'como montar reserva de emergência', 'guia', res, C),
    ('Guia prático: converter taxa anual em mensal sem errar', 'converter taxa anual em mensal', 'guia', tax, C),
    ('Guia prático: porcentagem, desconto e aumento sem complicação', 'como calcular porcentagem desconto', 'guia', pct, C),
    ('Guia prático: álcool ou gasolina, qual compensa', 'álcool ou gasolina qual compensa', 'guia', alc, C),
]

if __name__ == '__main__':
    d0 = date(2026, 12, 15)
    out, si, ss, sd = [], 0, 0, 0
    for k in range(60):
        d = d0 + timedelta(days=k)
        wd = d.weekday()
        if wd == 5:
            t, kw, it, cal, cat, tp = SABADO[ss]; ss += 1
        elif wd == 6:
            t, kw, it, cal, cat = DOMINGO[sd]; sd += 1; tp = 'guia'
        else:
            t, kw, it, cal, cat = SEMANA[si]; si += 1; tp = 'metodo' if cat == M else 'educacao'
        out.append(dict(id=k + 1, data_prevista=d.isoformat(), dia=['seg', 'ter', 'qua', 'qui', 'sex', 'sáb', 'dom'][wd], tipo=tp, titulo=t, palavra_chave=kw, intencao=it, calculadora=cal, categoria=cat, slug=slugify(t), status='fila'))
    assert si == len(SEMANA) and ss == len(SABADO) and sd == len(DOMINGO), (si, len(SEMANA), ss, len(SABADO), sd, len(DOMINGO))
    assert len({o['slug'] for o in out}) == 60
    with open(os.path.join(AQUI, 'pautas.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('60 pautas criadas. Primeira:', out[0]['slug'])
