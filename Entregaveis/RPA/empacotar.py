"""Gera dist/RPA_Zonari_RM553076.zip (PDF + robo/ com portal/ e evidencias/ + analise/ + prints + link_video.txt). Sem .md, .py nem .gitignore: o PDF é autossuficiente e o zip só guarda os artefatos reais.
Uso, em Entregaveis/RPA:  python empacotar.py   (--rascunho gera mesmo faltando PDF, link ou prints)."""
import sys
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
DIST = RAIZ / "dist"
ZIP = DIST / "RPA_Zonari_RM553076.zip"
PRINTS = ["assessment", "studio_main", "studio_navegador", "execucao_portal", "planilha_resultado", "resumo_messagebox"]
IGNORAR_DIRS = {".local", ".vercel", ".screenshots", "__pycache__", ".pytest_cache", ".objects", ".settings", ".tmh"}
ANALISE_EXT = {".xlsx", ".bpmn", ".png", ".pptx"}
SO_DEV = {".md", ".py", ".pyc", ".gitignore"}  # documentação e scripts de desenvolvimento, não vão ao zip


def faltas() -> list[str]:
    f = []
    if not (RAIZ / "relatorio/relatorio.pdf").exists():
        f.append("relatorio/relatorio.pdf (rode: python relatorio/gerar.py)")
    link = RAIZ / "video/link.txt"
    if not (link.exists() and link.read_text(encoding="utf-8").strip().startswith("http")):
        f.append("video/link.txt com a URL do vídeo (uma linha começando com http)")
    f += [f"relatorio/prints/{p}.png" for p in PRINTS if not (RAIZ / f"relatorio/prints/{p}.png").exists()]
    return f


def arquivos():
    """(origem, caminho no zip). Tudo de robo/ entra (inclui portal/ e, se existir, evidencias/relatos_aprovados.csv salvo pelo aluno)."""
    pdf = RAIZ / "relatorio/relatorio.pdf"
    if pdf.exists():
        yield pdf, "relatorio.pdf"
    link = RAIZ / "video/link.txt"
    if link.exists():
        yield link, "link_video.txt"
    for p in sorted((RAIZ / "robo").rglob("*")):
        rel = p.relative_to(RAIZ / "robo")
        if p.is_file() and not (set(rel.parts) & IGNORAR_DIRS) and p.name != ".gitkeep" and p.suffix not in SO_DEV and p.name not in SO_DEV:
            yield p, f"robo/{rel.as_posix()}"
    for p in sorted((RAIZ / "analise").rglob("*")):
        rel = p.relative_to(RAIZ / "analise")
        if p.is_file() and p.suffix in ANALISE_EXT and not (set(rel.parts) & IGNORAR_DIRS):
            yield p, f"analise/{rel.as_posix()}"
    for p in sorted((RAIZ / "relatorio/prints").glob("*.png")):
        yield p, f"prints/{p.name}"


def main():
    f = faltas()
    if f and "--rascunho" not in sys.argv:
        print("ERRO: faltam itens obrigatórios:\n  - " + "\n  - ".join(f) + "\n(use --rascunho para gerar mesmo assim)")
        return 1
    DIST.mkdir(exist_ok=True)
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for src, nome in arquivos():
            z.write(src, nome)
    print(f"{ZIP} gerado" + (" (RASCUNHO, faltam: " + "; ".join(f) + ")" if f else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
