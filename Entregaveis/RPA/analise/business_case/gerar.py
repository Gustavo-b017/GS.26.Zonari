"""Calcula o business case e gera business_case.md + onepager.pptx (a partir do modelo oficial da aula).

Uso: python gerar.py [caminho_do_modelo.pptx]  (ou variável ZONARI_MODELO_ONEPAGER; requer python-pptx)
Premissas ficam todas em P; mudou premissa, rode de novo.
"""
import copy
import os
import sys
from pathlib import Path

from pptx import Presentation
from pptx.util import Pt

AQUI = Path(__file__).parent
MODELO = os.environ.get("ZONARI_MODELO_ONEPAGER")  # modelo oficial da aula (fora do repo)

P = dict(
    relatos_dia=80, aht_min=4, dias_ano=260,          # premissas de mercado/piloto (confirmar com o autor)
    beneficio=0.83,                                    # resultado do assessment (F29): fração automatizável
    salario=2800.0, encargos=0.70, horas_mes=160,      # assistente administrativo SP, CLT; premissa de mercado
    valor_hora_curso=60.0,                             # referência do material (dados.roi.xlsx)
    dev_hora=60.0, dev_horas=80, manut_horas_mes=4,    # desenvolvimento e manutenção do robô (premissa)
    lic_comercial=1400.0, invest_comercial=12000.0,    # dados.roi.xlsx: licença/mês e porte Pequeno (Low Effort)
)


def brl(v, casas=0):
    return "R$ " + f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def pct(v):
    return f"{v * 100:.0f}%".replace(".", ",")


def calcular():
    p = P
    vh = p["salario"] * (1 + p["encargos"]) / p["horas_mes"]
    h_ano = p["relatos_dia"] * p["aht_min"] / 60 * p["dias_ano"]
    fte = h_ano / (8 * 260)
    h_lib = h_ano * p["beneficio"]
    r = dict(vh=vh, h_ano=h_ano, h_dia=h_ano / p["dias_ano"], fte=fte, h_lib=h_lib, h_lib_mes=h_lib / 12,
             custo_asis=h_ano * vh, custo_humano_tobe=(h_ano - h_lib) * vh,
             manut_mes=p["manut_horas_mes"] * p["dev_hora"], volume_mes=p["relatos_dia"] * p["dias_ano"] / 12)
    r["bruta_mes"] = r["h_lib_mes"] * vh
    for nome, lic, inv in (("A", 0.0, p["dev_horas"] * p["dev_hora"]), ("B", p["lic_comercial"], p["invest_comercial"])):
        liq = r["bruta_mes"] - lic - r["manut_mes"]
        custo_rec = 12 * (lic + r["manut_mes"])
        r[nome] = dict(lic=lic, inv=inv, liq_mes=liq, payback=inv / liq if liq > 0 else None,
                       liq_a1=liq * 12 - inv, roi1=(liq * 12 - inv) / (inv + custo_rec),
                       liq_a3=liq * 36 - inv, roi3=(liq * 36 - inv) / (inv + 3 * custo_rec),
                       custo_tobe=r["custo_humano_tobe"] + custo_rec)
    # ponto de virada: valor de cada execução automatizada x volume mensal mínimo
    v_exec = p["aht_min"] / 60 * vh * p["beneficio"]
    r["v_exec"] = v_exec
    r["virada"] = {}
    for nome in "AB":
        c = r[nome]
        fixo = c["lic"] + r["manut_mes"]
        r["virada"][nome] = {"zero": fixo / v_exec, "p24": (fixo + c["inv"] / 24) / v_exec, "p12": (fixo + c["inv"] / 12) / v_exec}
    # sensibilidade: valor-hora do material (R$ 60) no cenário B
    bruta60 = r["h_lib_mes"] * p["valor_hora_curso"]
    liq60 = bruta60 - p["lic_comercial"] - r["manut_mes"]
    r["s60"] = dict(bruta=bruta60, liq=liq60, payback=p["invest_comercial"] / liq60,
                    roi1=(liq60 * 12 - p["invest_comercial"]) / (p["invest_comercial"] + 12 * (p["lic_comercial"] + r["manut_mes"])))
    return r


def md(r):
    p, A, B, V = P, r["A"], r["B"], r["virada"]
    d = lambda x: f"{x:,.0f}".replace(",", ".")  # noqa: E731
    return f"""# Business case: triagem de relatos de moradores (Zonari)

Números gerados por `gerar.py` (premissas na seção 7). Processo avaliado em `../assessment/` (Low Effort, High Benefit, {r['fte']:.2f} FTE).
Diagramas em `../bpm/`; diagnóstico RPA vs. API em `../diagnostico_rpa_vs_api.md`.

## 1. Dor
Moradores e associações de bairro enviam relatos por formulário. Hoje um moderador voluntário copia cada relato, procura duplicados,
apaga dados pessoais (nome, CPF, telefone, inclusive escritos no texto), confere bairro, categoria e coordenada, decide publicar ou
segurar e digita o relato no Portal Zonari (tela de moderação do MVP). São {p['relatos_dia']} relatos/dia x {p['aht_min']} min = {r['h_dia']:.1f} h/dia
de trabalho repetitivo, com erro humano (5%) e risco LGPD quando um CPF escapa para o mapa público.

## 2. Benefícios
- Tempo: {pct(p['beneficio'])} do trabalho sai do moderador ({d(r['h_lib'])} h/ano liberadas, {r['h_lib_mes']:.0f} h/mês); ele só revisa a fila de exceções.
- LGPD: nome, CPF e telefone nunca saem da planilha (o robô só digita 6 campos não pessoais) e texto com indício de dado pessoal vai à revisão, sempre pela mesma regra.
- Tempo de publicação: a triagem roda todo dia no mesmo horário, sem depender da disponibilidade do voluntário.
- Padronização: mesmas regras (bairro, categoria, caixa geográfica de SP, tamanho do texto, palavras de alerta) para todo relato.
- Rastreabilidade: status e protocolo `ZN-NNNN` gravados por relato na própria planilha e resumo em Message Box por execução; duplicados são marcados `DUPLICADO` e não enviados.

## 3. Sistemas, FTE, frequência e tempo
| Item | Valor |
|---|---|
| Sistemas | Planilha Excel de relatos (entrada e resultado) e Portal Zonari no navegador (interface web, operada pela tela): 2 a 3 aplicativos |
| Frequência | Diária (execução agendada) |
| Volume | {p['relatos_dia']} relatos/dia ({d(r['volume_mes'])}/mês) |
| Tempo manual (AHT) | {p['aht_min']} min/relato = {r['h_dia']:.1f} h/dia = {d(r['h_ano'])} h/ano |
| FTE | {r['fte']:.2f} (assessment: {p['relatos_dia']} x {p['aht_min']} ÷ 60 ÷ 8 por dia útil) |
| Horas liberadas | {d(r['h_lib'])} h/ano ({r['fte'] * p['beneficio']:.2f} FTE) |

## 4. Custo anual As-Is x To-Be
Valor-hora do moderador = {brl(p['salario'])} x (1 + {pct(p['encargos'])} de encargos) ÷ {p['horas_mes']} h = **{brl(r['vh'], 2)}/h**.

| | As-Is | To-Be A (UiPath Community, piloto) | To-Be B (licença comercial) |
|---|---|---|---|
| Moderador (horas restantes/exceções) | {brl(r['custo_asis'])} | {brl(r['custo_humano_tobe'])} | {brl(r['custo_humano_tobe'])} |
| Licença do robô | n/a | R$ 0 | {brl(12 * p['lic_comercial'])} |
| Manutenção ({p['manut_horas_mes']} h/mês a {brl(p['dev_hora'])}/h) | n/a | {brl(12 * r['manut_mes'])} | {brl(12 * r['manut_mes'])} |
| **Total recorrente/ano** | **{brl(r['custo_asis'])}** | **{brl(A['custo_tobe'])}** | **{brl(B['custo_tobe'])}** |
| Investimento inicial (desenvolvimento) | n/a | {brl(A['inv'])} ({p['dev_horas']} h x {brl(p['dev_hora'])}) | {brl(B['inv'])} (porte Pequeno do material) |

Ressalva honesta: hoje o moderador é voluntário, então o "custo As-Is" é custo de oportunidade (quanto custaria contratar esse tempo),
não desembolso. O ganho real é capacidade e prazo de publicação; o financeiro abaixo mostra o que valeria se o trabalho fosse pago.

## 5. ROI e payback
Fórmulas do material (`calculo.roi.rpa`): bruta = horas liberadas/mês x valor-hora; líquida = bruta - licença - manutenção;
ano 1 = líquida x 12 - investimento; payback = investimento ÷ líquida; ROI = retorno líquido ÷ (investimento + custo recorrente).
Economia bruta mensal: **{brl(r['bruta_mes'])}** ({r['h_lib_mes']:.1f} h x {brl(r['vh'], 2)}).

| Métrica | A: Community (piloto) | B: licença comercial |
|---|---|---|
| Economia líquida mensal | {brl(A['liq_mes'])} | {brl(B['liq_mes'])} |
| Payback | {A['payback']:.1f} meses | {B['payback']:.1f} meses |
| Retorno líquido 1º ano | {brl(A['liq_a1'])} | {brl(B['liq_a1'])} |
| **ROI 1º ano** | **{pct(A['roi1'])}** | **{pct(B['roi1'])}** |
| Retorno líquido em 3 anos | {brl(A['liq_a3'])} | {brl(B['liq_a3'])} |
| **ROI 3 anos (acumulado)** | **{pct(A['roi3'])}** | **{pct(B['roi3'])}** |

Sensibilidade: com o valor-hora de referência do material (R$ 60/h) no cenário B, economia bruta {brl(r['s60']['bruta'])}/mês,
líquida {brl(r['s60']['liq'])}/mês, payback {r['s60']['payback']:.1f} meses, ROI 1º ano {pct(r['s60']['roi1'])}.
Leitura: o cenário B é o conservador. O piloto acadêmico roda no cenário A.

## 6. Ponto de virada de volume
Valor de cada relato automatizado = {p['aht_min']} min x {brl(r['vh'], 2)}/h x {pct(p['beneficio'])} = {brl(r['v_exec'], 2)}.
Volume mínimo = (licença + manutenção + investimento ÷ prazo) ÷ valor por relato (fórmula de `ponto.de.virada.volume`).

| Objetivo | A: Community | B: licença comercial |
|---|---|---|
| Sem prejuízo mensal | {d(V['A']['zero'])}/mês ({V['A']['zero'] / 21.7:.0f}/dia) | {d(V['B']['zero'])}/mês ({V['B']['zero'] / 21.7:.0f}/dia) |
| Payback em 24 meses | {d(V['A']['p24'])}/mês ({V['A']['p24'] / 21.7:.0f}/dia) | {d(V['B']['p24'])}/mês ({V['B']['p24'] / 21.7:.0f}/dia) |
| Payback em 12 meses | {d(V['A']['p12'])}/mês ({V['A']['p12'] / 21.7:.0f}/dia) | {d(V['B']['p12'])}/mês ({V['B']['p12'] / 21.7:.0f}/dia) |

Volume do piloto: {d(r['volume_mes'])}/mês ({p['relatos_dia']}/dia). Com licença comercial a folga é pequena (payback em 12 meses exige
~{V['B']['p12'] / 21.7:.0f}/dia); abaixo disso o robô só se paga diluído em um portfólio de robôs.

## 7. Premissas (confirmar com o autor)
- Volume {p['relatos_dia']}/dia, AHT {p['aht_min']} min, frequência diária, 260 dias úteis: premissas do piloto, sem medição real (o app ainda não tem tráfego).
- Salário de assistente administrativo em SP de {brl(p['salario'])} e encargos de {pct(p['encargos'])}: premissa de mercado (o material de aula não traz esse cargo;
  `dados.cargo.salario.exemplo.xlsx` tem estagiário R$ 1.800 e analista júnior R$ 4.500). Referência alternativa do material: R$ 60/h.
- Licença comercial R$ {p['lic_comercial']:,.0f}/mês e investimento R$ {p['invest_comercial']:,.0f}: valores do material (`dados.roi.xlsx`, porte Pequeno para Low Effort),
  usados como proxy de UiPath Unattended + Orchestrator; preço real de mercado varia e deve ser cotado.
- Desenvolvimento {p['dev_horas']} h e manutenção {p['manut_horas_mes']} h/mês a {brl(p['dev_hora'])}/h: estimativa do autor.
- Percentuais do assessment (exceções 15%, erros 5%): estimativas, não medidas.

## 8. Riscos e mitigação
| Risco | Mitigação |
|---|---|
| Baixo volume deixa o retorno marginal com licença comercial | Usar Community no piloto; revisar no ponto de virada; diluir em portfólio |
| Mudança no formato do formulário/planilha quebra o robô | Validar antes de digitar; conferir o protocolo devolvido pelo portal (`FALHA NO ENVIO` é refeito na execução seguinte); `Try Catch` não usado por restrição didática |
| Mascaramento deixa passar dado pessoal em texto livre | Palavras-chave (cpf, telefone, whats) no texto + fila de revisão humana + teste com amostras sintéticas |
| Falso positivo/negativo nas palavras de alerta | Lista versionada; relato duvidoso vai para revisão, nunca é descartado em silêncio |
| Volume real diferente do estimado | Medir com o resumo da execução e a coluna de status e recalcular este documento |
| Robô vira dívida quando o app tiver backend próprio | Tratar como solução tática; migrar a validação para o backend (ver diagnóstico) |

## 9. Benefícios não financeiros
LGPD (anonimização padronizada e auditável), menor tempo entre o relato e a publicação, padronização dos critérios de moderação,
rastreabilidade por log, e moderador voluntário dedicado a casos que exigem julgamento (tom "atenção", nunca "perigo").
"""


def preencher_ppt(r, modelo):
    prs = Presentation(modelo)
    sl = prs.slides[0]
    S = {s.shape_id: s for s in sl.shapes}
    p, B, A = P, r["B"], r["A"]

    def um_run(shape, texto):
        par = shape.text_frame.paragraphs[0]
        par.runs[0].text = texto
        for extra in par.runs[1:]:
            extra._r.getparent().remove(extra._r)
        for outro in shape.text_frame.paragraphs[1:]:
            outro._p.getparent().remove(outro._p)

    def lista(shape, titulo, itens):
        tf = shape.text_frame
        par = tf.paragraphs
        molde = copy.deepcopy(par[1]._p)
        par[0].runs[0].text = titulo
        par[0].runs[0].font.size = Pt(14)
        for x in par[0].runs[1:]:
            x._r.getparent().remove(x._r)
        for outro in par[1:]:
            outro._p.getparent().remove(outro._p)
        for it in itens:
            novo = copy.deepcopy(molde)
            tf._txBody.append(novo)
            rs = novo.findall(".//{http://schemas.openxmlformats.org/drawingml/2006/main}r")
            rs[0].find("{http://schemas.openxmlformats.org/drawingml/2006/main}t").text = it
            rs[0].find("{http://schemas.openxmlformats.org/drawingml/2006/main}rPr").set("sz", "1400")
            for extra in rs[1:]:
                novo.remove(extra)

    um_run(S[4], "Triagem de relatos de moradores")
    um_run(S[6], "Robô UiPath valida e separa relatos e registra os válidos no Portal Zonari")
    um_run(S[29], "Area: Moderação comunitária (Zonari)")
    lista(S[8], "Pontos de dor:", ["Cópia manual de 80 relatos/dia", "CPF/telefone no texto (risco LGPD)", "Duplicados e erro de digitação"])
    lista(S[19], "Benefícios", ["83% do trabalho automatizado", "LGPD e regras padronizadas", "Moderador só revisa exceções"])
    lista(S[2], "Risco", ["Volume baixo: licença comercial paga pouco", "Mudança no formulário quebra o robô"])
    um_run(S[22], "Sistemas Envolvidos: Planilha xlsx e Portal Zonari (web)")
    um_run(S[23], f"Quantidade de FTE: {r['fte']:.2f}".replace(".", ","))
    um_run(S[24], f"Quantas vezes acontece: {p['relatos_dia']}/dia")
    um_run(S[25], f"Tempo de Execução: {r['h_dia']:.1f}h/dia".replace(".", ","))
    um_run(S[26], f"Valor gasto por ano: {brl(r['custo_asis'])}")
    um_run(S[27], f"ROI 1º ano: {pct(A['roi1'])} (piloto) / {pct(B['roi1'])} (licença)")
    prs.save(AQUI / "onepager.pptx")


if __name__ == "__main__":
    modelo = sys.argv[1] if len(sys.argv) > 1 else MODELO
    if not modelo:
        sys.exit("Informe o modelo oficial (one-pager .pptx) como argumento ou em ZONARI_MODELO_ONEPAGER.")
    res = calcular()
    (AQUI / "business_case.md").write_text(md(res), encoding="utf-8")
    preencher_ppt(res, modelo)
    print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in res.items() if k not in ("A", "B", "virada", "s60")})
    print(res["A"]); print(res["B"]); print(res["virada"]); print(res["s60"])
