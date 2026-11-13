"""Gera arquitetura.png e cicd.png (matplotlib puro). Uso, em Entregaveis/DevOps/relatorio:  python diagrama.py"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

AQUI = Path(__file__).resolve().parent
AZUL, VERDE, CINZA, LAR, VERM = "#dbe9fb", "#dff3e3", "#eceff3", "#fdebd0", "#fdecea"


def nova(w, h):
    fig, ax = plt.subplots(figsize=(w / 10, h / 10), dpi=150)
    ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off")
    return fig, ax


def caixa(ax, x, y, w, h, txt, fc=CINZA, ec="#555", fs=8, bold=False, ls="-", va="center", ty=None):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.2", fc=fc, ec=ec, lw=1.1, ls=ls))
    ax.text(x + w / 2, ty if ty is not None else y + h / 2, txt, ha="center", va=va, fontsize=fs,
            fontweight="bold" if bold else "normal", linespacing=1.35)


def seta(ax, x1, y1, x2, y2, rot=None, cor="#333", ls="-", dx=0, dy=1.6):
    ax.annotate("", (x2, y2), (x1, y1), arrowprops=dict(arrowstyle="-|>", color=cor, lw=1.3, ls=ls))
    if rot:
        ax.text((x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy, rot, ha="center", fontsize=6.6, color="#333",
                bbox=dict(fc="white", ec="none", pad=0.8), zorder=5)


def arquitetura():
    fig, ax = nova(120, 82)
    ax.text(60, 78.5, "Zonari: arquitetura de produção (Azure App Service, East US)", ha="center", fontsize=12, fontweight="bold")
    caixa(ax, 2, 50, 20, 12, "Cidadão\n(navegador\nno celular)", AZUL, bold=True)
    # Azure
    ax.add_patch(FancyBboxPatch((30, 8), 62, 64, boxstyle="round,pad=0.3,rounding_size=1.5", fc="white", ec="#0b5cad", lw=1.8))
    ax.text(61, 69, "Azure: grupo de recursos rg-zonari (East US)", ha="center", fontsize=8.5, fontweight="bold", color="#0b5cad")
    caixa(ax, 33, 38, 56, 27, "", "#f4f8fd", ec="#0b5cad", ls="--")
    ax.text(61, 62.4, "App Service plan plan-zonari (B1, Linux)  |  Web App zonari-gs", ha="center", fontsize=7.4, fontweight="bold")
    caixa(ax, 36, 42, 50, 15, "Contêiner único (imagem do GHCR)\nFastAPI /api/* (5 contextos DDD) + build do React\n"
          "Visão: Tesseract + OpenCV  |  HTTPS Only, Always On\nHealth check do App Service em /api/health", VERDE, fs=7.2)
    caixa(ax, 33, 12, 26, 20, "Application Insights\nappi-zonari\n\ntelemetria, logs e\nteste de disponibilidade\nzonari-health (5 min, 5 regiões)", LAR, fs=7)
    caixa(ax, 63, 12, 26, 20, "Alertas (Azure Monitor)\n\nalerta-5xx-zonari\n(Http5xx > 5 em 5 min)\nzonari-health-appi-zonari\n(2+ locais com falha)", LAR, fs=7)
    seta(ax, 22, 56, 36, 56, "HTTPS")
    seta(ax, 61, 42, 46, 32, "telemetria", dx=-5, dy=0)
    seta(ax, 61, 42, 76, 32, "métrica Http5xx", dx=7, dy=0)
    seta(ax, 59, 22, 63, 22, None)
    # externos
    caixa(ax, 98, 56, 20, 10, "Postgres (Supabase)\nDATABASE_URL", AZUL, fs=7.2, bold=True)
    caixa(ax, 98, 42, 20, 9, "OpenRouter (LLM)\nOPENROUTER_API_KEY\n(opcional)", AZUL, fs=6.8)
    seta(ax, 86, 52, 98, 61, "SQL", dy=1.8)
    seta(ax, 86, 49, 98, 46.5, "API", dy=1.5)
    caixa(ax, 98, 14, 20, 12, "Grupo de ações\nag-zonari\ne-mail da equipe\n(email-equipe)", VERM, fs=7.2, bold=True)
    seta(ax, 89, 22, 98, 20, "aviso")
    # GitHub / GHCR
    caixa(ax, 2, 22, 22, 12, "GitHub Actions\nmvp.yml\n(testes, imagem, deploy)", AZUL, fs=7.2, bold=True)
    caixa(ax, 2, 4, 22, 11, "GHCR (público)\nghcr.io/gustavo-b017/\nzonari:sha e latest", VERDE, fs=7)
    seta(ax, 13, 22, 13, 15.4, "push da imagem", dx=7, dy=0)
    seta(ax, 24, 9.5, 36, 42, "puxa a imagem", dx=2, dy=-4)
    seta(ax, 24, 30, 33, 44, "deploy (publish profile)", dx=-2, dy=6)
    fig.savefig(AQUI / "arquitetura.png", bbox_inches="tight", facecolor="white")


def cicd():
    fig, ax = nova(130, 30)
    ax.text(65, 27.2, "Pipeline de CI/CD (.github/workflows/mvp.yml)", ha="center", fontsize=11, fontweight="bold")
    etapas = [("push em main", "ou pull request\npara main", AZUL), ("1. testes", "pytest (backend)\nbuild do front", VERDE),
              ("2. imagem", "build e push no GHCR\ntags sha e latest\n(só em push)", VERDE),
              ("3. deploy", "só push na main com\nZONARI_DEPLOY_ATIVO=true\nenvironment producao", LAR),
              ("health check", "curl /api/health\naté 10 tentativas,\n15 s de intervalo", VERDE)]
    for i, (t, c, fc) in enumerate(etapas):
        x = 2 + i * 26
        caixa(ax, x, 5, 21, 17, "", fc)
        ax.text(x + 10.5, 18, t, ha="center", fontsize=8.5, fontweight="bold")
        ax.text(x + 10.5, 11, c, ha="center", va="center", fontsize=6.8, linespacing=1.35)
        if i:
            seta(ax, x - 4.6, 13.5, x - 0.2, 13.5)
    fig.savefig(AQUI / "cicd.png", bbox_inches="tight", facecolor="white")


if __name__ == "__main__":
    arquitetura()
    cicd()
    print("arquitetura.png e cicd.png gerados")
