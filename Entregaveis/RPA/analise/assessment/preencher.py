"""Preenche a cópia do modelo oficial (Process Assessment Tool) e calcula o resultado em Python.

Uso: python preencher.py [caminho_do_modelo.xlsx]  (ou variável ZONARI_MODELO_ASSESSMENT)

Por que XML direto e não openpyxl.save: o modelo tem listas suspensas (dataValidation x14)
que o openpyxl descarta ao salvar. Aqui só as células de resposta (coluna E) são escritas;
fórmulas, estilos, nomes definidos e validações ficam intactos. O Excel recalcula ao abrir.
"""
import os
import re
import sys
import warnings
import zipfile
from pathlib import Path

import openpyxl

warnings.filterwarnings("ignore")
AQUI = Path(__file__).parent
MODELO = os.environ.get("ZONARI_MODELO_ASSESSMENT")  # modelo oficial da aula (fora do repo)
SAIDA = AQUI / "process_assessment_zonari.xlsx"

# célula -> (resposta, faixa do Scorecard com as opções válidas, ou None para número livre)
RESPOSTAS = {
    "E6": ("Digital e Estruturada", "D16:D19"),
    "E7": ("Mudança Muito Pequena", "D26:D30"),
    "E8": ("Nenhuma mudança esperada", "D35:D39"),
    "E12": (1, None),          # moderadores (pessoas) necessários hoje
    "E13": ("Diariamente", "D46:D51"),
    "E14": (80, None),         # relatos por DIA (mesmo período da frequência)
    "E15": (4, None),          # AHT em minutos
    "E16": (0.05, None),       # erros humanos (digitação / dado pessoal esquecido)
    "E17": ("Evento raro, difícil de prever, de curta duração", "D56:D59"),
    "E18": ("De 10 a 15 etapas", "D66:D70"),
    "E19": ("O processo envolve decisões simples (sim/não)", "D73:D75"),
    "E20": (0.15, None),       # casos que não concluem sozinhos (vão à revisão humana)
    "E21": ("De 2 a 3 aplicativos", "D80:D83"),
    "E22": ("Não", "D88:D89"),
    "E23": (1, None),          # 100% digital
    "E24": ("Não", "D94:D95"),
    "E25": ("80% ou mais", "D100:D103"),
}


def calcular(wb):
    """Replica as fórmulas da planilha. Retorna dict com resultados."""
    sc = wb["Scorecard"]
    pts = lambda faixa, resp: dict((r[0].value, r[1].value) for r in sc[faixa[0]:faixa[1]])[resp]  # noqa: E731
    R = {k: v[0] for k, v in RESPOSTAS.items()}
    freq = {"Diariamente": 260, "Semanalmente": 52, "Quinzenalmente": 26, "Mensalmente": 12,
            "Trimestralmente": 4, "Anualmente": 1}[R["E13"]]
    apps = pts(("D80", "E83"), R["E21"]); steps = pts(("D66", "E70"), R["E18"])
    logic = pts(("D73", "E75"), R["E19"]); data = pts(("D100", "E103"), R["E25"])
    thin = pts(("D88", "E89"), R["E22"]); ocr = pts(("D94", "E95"), R["E24"])
    st_proc = pts(("D26", "E30"), R["E7"]); st_app = pts(("D35", "E39"), R["E8"])
    fte = freq * R["E14"] * R["E15"] / 60 / 8 / 260

    def facil(stab):
        return min(1.0, (0.1 * stab + 0.1 * apps + 0.1 * steps + 0.3 * logic + 0.4 * data) * thin * ocr)

    faixa_f = lambda v: "Low Effort" if v <= .35 else "Medium Effort" if v <= .65 else "High Effort"  # noqa: E731
    ben = max(0.0, R["E23"] * (1 - R["E20"] - 0.5 * data - 0.1 * logic))
    faixa_b = ("Low Benefit" if ben <= .10 else "Medium Low Benefit" if ben <= .35
               else "Medium High Benefit" if ben < .65 else "High Benefit")
    return dict(freq=freq, apps=apps, steps=steps, logic=logic, data=data, thin=thin, ocr=ocr,
                st_proc=st_proc, st_app=st_app, fte=fte,
                fac_excel=facil(0.0), fac_estab=facil(max(st_proc, st_app)), faixa_f=faixa_f,
                ben=ben, faixa_b=faixa_b, horas=ben * fte * 260 * 8, erros=ben)


def celula(ref, estilo, valor):
    if isinstance(valor, str):
        t = valor.replace("&", "&amp;").replace("<", "&lt;")
        return f'<c r="{ref}" s="{estilo}" t="inlineStr"><is><t>{t}</t></is></c>'
    return f'<c r="{ref}" s="{estilo}"><v>{valor}</v></c>'


def preencher(modelo):
    wb = openpyxl.load_workbook(modelo, data_only=False)
    sc = wb["Scorecard"]
    for ref, (v, faixa) in RESPOSTAS.items():
        if faixa:
            validas = [c.value for r in sc[faixa] for c in r]
            assert v in validas, f"{ref}: '{v}' não casa com o Scorecard {faixa}: {validas}"
    res = calcular(wb)
    with zipfile.ZipFile(modelo) as zi, zipfile.ZipFile(SAIDA, "w", zipfile.ZIP_DEFLATED) as zo:
        for item in zi.infolist():
            dados = zi.read(item.filename)
            if item.filename == "xl/worksheets/sheet1.xml":
                xml = dados.decode("utf-8")
                for ref, (v, _) in RESPOSTAS.items():
                    xml, n = re.subn(rf'<c r="{ref}" s="(\d+)"\s*/>', lambda m: celula(ref, m.group(1), v), xml)
                    assert n == 1, f"célula {ref} não encontrada vazia no modelo"
                dados = xml.encode("utf-8")
            elif item.filename == "xl/workbook.xml":  # força recálculo ao abrir
                dados = dados.decode("utf-8").replace("<calcPr ", '<calcPr fullCalcOnLoad="1" ', 1).encode("utf-8")
            elif item.filename == "xl/calcChain.xml":
                pass
            zo.writestr(item, dados)
    return res


def relatorio(r):
    L = ["# Resultado calculado do assessment (conferência com o Excel)", "",
         "Gerado por `preencher.py`. Abra `process_assessment_zonari.xlsx` no Excel e compare com as células F28/E28, F29/E29, F12, E33.", "",
         "## Respostas gravadas (coluna E)", "", "| Célula | Pergunta | Resposta |", "|---|---|---|"]
    perg = {"E6": "Tipo de entrada", "E7": "Estabilidade do processo (6 meses)", "E8": "Estabilidade dos aplicativos",
            "E12": "Funcionários necessários hoje", "E13": "Frequência", "E14": "Volume por frequência (relatos/dia)",
            "E15": "AHT (min/relato)", "E16": "Erros humanos", "E17": "Picos", "E18": "Etapas",
            "E19": "Decisões", "E20": "Casos não concluídos (exceções)", "E21": "Aplicativos", "E22": "Máquina virtual",
            "E23": "% digital", "E24": "Entrada escaneada (OCR)", "E25": "% estruturado"}
    for ref, (v, _) in RESPOSTAS.items():
        L.append(f"| {ref} | {perg[ref]} | {f'{v:.0%}' if isinstance(v, float) or ref == 'E23' else v} |")
    L += ["", "Todas as respostas de lista foram verificadas contra o texto exato das opções do Scorecard (sem #N/A).", "",
          "## Resultados", "", "| Resultado | Valor | Como |", "|---|---|---|",
          f"| Facilidade de implementação (F28, como o Excel calcula) | **{r['fac_excel']:.1%} - {r['faixa_f'](r['fac_excel'])}** | 10%·{r['apps']} + 10%·{r['steps']} + 30%·{r['logic']} + 40%·{r['data']}, estabilidade = 0 (ver observação) |",
          f"| Facilidade contando estabilidade (conferência) | {r['fac_estab']:.1%} - {r['faixa_f'](r['fac_estab'])} | soma 10%·{max(r['st_proc'], r['st_app'])} |",
          f"| Benefício/adequação (F29) | **{r['ben']:.1%} - {r['faixa_b']}** | 100%·(1 - 15% - 50%·{r['data']} - 10%·{r['logic']}) |",
          f"| FTEs equivalentes (F12) | **{r['fte']:.3f}** | {r['freq']} · 80 · 4 ÷ 60 ÷ 8 ÷ 260 |",
          f"| Largura de banda liberada (E33) | **{r['horas']:,.1f} h/ano** | benefício · FTE · 260 · 8 |",
          f"| Redução de erros (E34) | {r['erros']:.1%} | = benefício |", "",
          "## Observações para o print", "",
          "- Estabilidade: o nome definido `Stability` do modelo aponta para E10 (célula vazia), não para F7/F8. "
          "Por isso a facilidade do Excel ignora a estabilidade (10% do peso). Com ela contada o resultado muda de "
          f"{r['fac_excel']:.1%} para {r['fac_estab']:.1%}: a faixa continua Low Effort. Modelo mantido intacto.",
          "- E30 (facilidade de desenvolvimento) compara com textos em inglês e mostrará a mensagem de CoE; ignorar, conforme a aula.",
          "- Volume (80) e frequência (Diariamente) estão no mesmo período (dia).",
          "- Se o Excel mostrar valores diferentes dos acima, a planilha de origem pode ter sido alterada; recalcule com F9."]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    modelo = sys.argv[1] if len(sys.argv) > 1 else MODELO
    if not modelo:
        sys.exit("Informe o modelo oficial (Process Assessment Tool .xlsx) como argumento ou em ZONARI_MODELO_ASSESSMENT.")
    res = preencher(modelo)
    (AQUI / "resultado_calculado.md").write_text(relatorio(res), encoding="utf-8")
    print(f"{res['fac_excel']:.3f} {res['faixa_f'](res['fac_excel'])} | {res['ben']:.3f} {res['faixa_b']} | FTE {res['fte']:.3f} | {res['horas']:.1f} h/ano")
