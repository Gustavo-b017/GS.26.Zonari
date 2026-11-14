"""Gera docs/arquitetura.png (matplotlib puro). Uso, em Entregaveis/Dados:  python relatorio/diagrama.py"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

RAIZ = Path(__file__).resolve().parent.parent
AZUL, VERDE, CINZA, VERM, LAR = "#dbe9fb", "#dff3e3", "#eceff3", "#c0392b", "#fdebd0"

fig, ax = plt.subplots(figsize=(16, 9), dpi=130)
ax.set_xlim(0, 160); ax.set_ylim(0, 90); ax.axis("off")


def caixa(x, y, w, h, txt, fc=CINZA, ec="#555", fs=8, bold=False, ls="-", va="center", ty=None):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=1", fc=fc, ec=ec, lw=1.1, ls=ls))
    ax.text(x + w / 2, ty if ty is not None else y + h / 2, txt, ha="center", va=va, fontsize=fs,
            fontweight="bold" if bold else "normal", linespacing=1.35)


def seta(x1, y1, x2, y2, cor="#333", ls="-", rad=0):
    ax.annotate("", (x2, y2), (x1, y1), arrowprops=dict(arrowstyle="-|>", color=cor, lw=1.3, ls=ls, connectionstyle=f"arc3,rad={rad}"))


def lgpd(x, y, txt, w=19):
    ax.text(x + w / 2, y, txt, ha="center", va="center", fontsize=6.8, color=VERM, fontweight="bold", linespacing=1.3)


ax.text(80, 87.2, "Zonari: arquitetura do pipeline de dados (ELT medalhão)", ha="center", fontsize=15, fontweight="bold")

# fontes
caixa(2, 54, 26, 20, "Portal SSP-SP (público)\n\níndice JSON\n+ SPDadosCriminais_AAAA.xlsx\n(BOs reais)", AZUL, fs=8)
caixa(2, 20, 26, 22, "Relatos de moradores\n(FICTÍCIOS)\n\nrelatos_ficticios.csv\n(gerados, seed fixa)", AZUL, fs=8)
ax.text(15, 78, "FONTES", ha="center", fontsize=8, color="#666", fontweight="bold")

# airflow
ax.add_patch(FancyBboxPatch((32, 6), 90, 77, boxstyle="round,pad=0.2,rounding_size=1.5", fc="white", ec="#2c3e50", lw=1.8))
ax.text(77, 79.6, "Airflow 2.10.5 (Docker, airflow standalone)  |  DAG zonari_bo_h3", ha="center", fontsize=9.5, fontweight="bold")
tasks = ["extrair", "raw_ssp", "raw_relatos", "bronze", "silver", "gold", "qualidade", "exportar", "exportar_app"]
tw, gap, x0, ty = 8.4, 1.1, 34.2, 64
cx = {}
for i, t in enumerate(tasks):
    x = x0 + i * (tw + gap)
    caixa(x, ty, tw, 10, t, VERDE, fs=5.6, bold=True)
    cx[t] = x + tw / 2
    if i:
        seta(x - gap, ty + 5, x, ty + 5)
ax.text(77, 62.2, "tasks lineares: o DuckDB aceita um escritor por vez", ha="center", fontsize=7, color="#555", style="italic", bbox=dict(fc="white", ec="none", pad=1), zorder=5)

# duckdb
ax.add_patch(FancyBboxPatch((34, 9), 86, 48, boxstyle="round,pad=0.2,rounding_size=1.2", fc="#f7f9fb", ec="#7f8c8d", lw=1.2, ls="--"))
ax.text(77, 54.5, "DuckDB único: data/zonari.duckdb (um schema por camada)", ha="center", fontsize=8.5, fontweight="bold",
        bbox=dict(fc="#f7f9fb", ec="none", pad=1.5), zorder=5)
camadas = [
    ("raw", "raw.ssp_bo\nraw.relatos\nraw.ingest_log\n\ntudo VARCHAR\n+ linhagem", "sem rua/número; só S.PAULO\ncom lat/lon utilizáveis\n(o resto só é contado)"),
    ("bronze", "bronze.ssp_bo\nbronze.relatos\n\ntipagem, flag_*,\ndedup técnica", "lat/lon só até aqui"),
    ("silver", "silver.ssp_bo\nsilver.relatos\n\ndedup de negócio,\nsem flag bloqueante,\ncategoria, período", "só H3 res 9\n(sem lat/lon)"),
    ("gold", "gold.atencao_hexagono\n+ serie_mensal_\nhexagono\n+ atencao_trimestral\n\nestado atual e\nlinha do tempo", "só H3 res 9"),
]
lx = {}
for i, (nome, corpo, nota) in enumerate(camadas):
    x = 36 + i * 21
    caixa(x, 24, 19, 24, "", AZUL if i < 2 else LAR, ec="#555")
    ax.text(x + 9.5, 45.5, nome.upper(), ha="center", fontsize=9, fontweight="bold")
    ax.text(x + 9.5, 35.5, corpo, ha="center", va="center", fontsize=6.6, linespacing=1.3)
    lgpd(x, 19.5, nota)
    lx[nome] = x + 9.5
    if i:
        seta(x - 2, 36, x, 36)
for t, c in (("raw_ssp", "raw"), ("raw_relatos", "raw"), ("bronze", "bronze"), ("silver", "silver"), ("gold", "gold")):
    seta(cx[t], ty, lx[c] + (-3 if t == "raw_ssp" else 3 if t == "raw_relatos" else 0), 48.2, "#888", "--")
caixa(36, 10.5, 82, 5, "LGPD: LOGRADOURO e NUMERO_LOGRADOURO nunca são lidos (não existem em nenhuma camada). Relatos sem dado pessoal.",
      "#fdecea", ec=VERM, fs=6.4, bold=False)

# saídas
ax.text(142, 78, "SAÍDAS", ha="center", fontsize=8, color="#666", fontweight="bold")
caixa(130, 62, 28, 12, "Export JSON\nhexagono_01..10.json\n(top N, formato da GenAI)", VERDE, fs=7.2)
caixa(130, 51, 28, 7, "IA Generativa\naviso --arquivo", AZUL, fs=7.6, bold=True)
caixa(130, 35, 28, 11, "Semente do MVP\nhexagonos.csv (12 meses,\nsem dado pessoal)", VERDE, fs=7.2)
caixa(130, 22, 28, 8, "MVP: mapa de atenção\n(hexágonos H3 res 9)", AZUL, fs=7.6, bold=True)
caixa(130, 6, 28, 12, "Relatório de qualidade\nqualidade.json\n(contagens, % de flags,\nremovidos por etapa)", VERDE, fs=7.2)
seta(cx["exportar"], ty + 10, 130, 70, rad=-0.35)
seta(144, 62, 144, 58)
seta(cx["exportar_app"] + 3, ty, 130, 40.5, rad=-0.15)
seta(144, 35, 144, 30)
seta(cx["qualidade"], ty, cx["qualidade"], 57.2, "#888", "--")  # qualidade lê as camadas
seta(120.4, 12, 130, 12)

# entradas
seta(28, 63, 32, 70)
seta(28, 31, 36, 34, "#333")
ax.text(15, 48, "LOGRADOURO e NUMERO_"+"\nLOGRADOURO nunca entram;\nlat/lon só até a bronze;\nda silver em diante,\nsó H3 res 9", ha="center", va="center", fontsize=6.8, color=VERM, fontweight="bold")

out = RAIZ / "docs" / "arquitetura.png"
out.parent.mkdir(exist_ok=True)
fig.savefig(out, bbox_inches="tight", facecolor="white")
print(out)
