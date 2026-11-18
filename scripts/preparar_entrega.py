"""Monta o pacote de entrega de uma disciplina em Pre.Entrega/<Disciplina>/: SÓ o que a professora corrige, arquivos soltos
(sem zip, sem .md). O checklist (ENTREGA) vai para docs/entregas/<Disciplina>.md, versionado. O dono compacta e envia.

Uso, na raiz do repo:  python scripts/preparar_entrega.py <Disciplina> [--parcial] [--reenvio]
A fonte (Entregaveis/<Disciplina>/) nunca é alterada. Recusa se faltar artefato obrigatório, se a disciplina já estiver
em Entregue/ (salvo --reenvio, que nunca toca em Entregue/) ou se houver bloqueio declarado; nesses casos nada é criado.
Rodar de novo recria a pasta do pacote limpa.
Mapeamento único: DISCIPLINAS abaixo (o que o enunciado pede: docs/oficial/desafio-gs-citizentech.md, seção 4)."""
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PRAZO = "19/11/2026 23h55"
PORTAL = "Portal da disciplina no ambiente virtual FIAP (um envio só, feito pelo Gustavo)"

# arquivos: (origem relativa a Entregaveis/<Disc>, nome no pacote); obrigatorios: (origem, o que falta);
# links: repo, mvp, video, makerworld; bloqueio: motivo que impede empacotar hoje; zip: gerado por empacotar.py da disciplina.
DISCIPLINAS = {
    "Dados": dict(
        nome="Big Data Architecture & Data Integration", onde=PORTAL, links=["repo"],
        arquivos=[("relatorio/relatorio.pdf", "Zonari_Dados.pdf")],
        obrigatorios=[("relatorio/relatorio.pdf", "PDF de Dados (ver Entregaveis/Dados/CLAUDE.md)")],
        pede="Link do repositório + 1 PDF com diagrama de arquitetura e dicionário de dados.",
        checklist=["PDF abre e tem diagrama de arquitetura e dicionário de dados", "Link do repositório abre sem login"]),
    "Visão.Computacional": dict(
        nome="Applied Computer Vision", onde=PORTAL, links=["repo"],
        arquivos=[("relatorio/relatorio.pdf", "Zonari_Visao.pdf")],
        obrigatorios=[("relatorio/relatorio.pdf", "PDF (python -m relatorio.gerar em Entregaveis/Visão.Computacional)")],
        pede="Link público do repositório + 1 PDF com documentação e resultados.",
        checklist=["PDF abre e traz documentação e resultados", "Repositório público abre sem login"]),
    "DevOps": dict(
        nome="Secure DevOps Tools & Cloud Computing", onde=PORTAL, links=["mvp", "repo"],
        arquivos=[("relatorio/relatorio.pdf", "Zonari_DevOps.pdf")],
        obrigatorios=[("relatorio/relatorio.pdf", "PDF (python diagrama.py && python gerar.py em Entregaveis/DevOps/relatorio)")],
        pede="1 PDF com links clicáveis (URL do MVP e repositório), CI/CD, segurança e monitoramento.",
        checklist=["PDF abre; links do MVP e do repositório clicam", "MVP no ar: /api/health responde 200",
                   "Prints do Azure e do GitHub legíveis"]),
    "BI.Pitch": dict(
        nome="Business Intelligence & Startup Development", onde=PORTAL, links=["mvp", "repo", "video"],
        arquivos=[("relatorio/relatorio.pdf", "Zonari_BI_Pitch.pdf")],
        obrigatorios=[("relatorio/relatorio.pdf", "PDF (python gerar.py em Entregaveis/BI.Pitch/relatorio)"),
                      ("video/link.txt", "URL do vídeo-pitch (uma linha com http) em Entregaveis/BI.Pitch/video/link.txt")],
        pede="1 PDF com Lean Canvas, modelo de negócio e links clicáveis (vídeo do pitch, MVP, repositório).",
        checklist=["PDF abre; links do vídeo, do MVP e do repositório clicam", "Vídeo público, com o autor em todos os blocos"]),
    "Maker.Lab": dict(
        nome="Project-Based Maker Lab", onde="Portal da disciplina e Teams (o enunciado cita os dois: cabeçalho = portal, seção 9 = Teams; enviar nos dois). Arquivos de fabricação também pelo Teams (seção 5.5)", links=["makerworld", "proto", "repo"],
        arquivos=[("relatorio/relatorio.pdf", "Zonari_Maker_Lab.pdf"), ("prototipo_virtual/prototipo_virtual.html", "Zonari_Prototipo_Virtual.html"),
                  ("fabricacao/maquete/maquete_completa.stl", "maquete_completa.stl")],  # STL: impressão pelo aluno dispensada pelo professor [DECIDIDO 2026-11-17]
        obrigatorios=[("relatorio/relatorio.pdf", "PDF (python gerar.py em Entregaveis/Maker.Lab/relatorio)"),
                      ("prototipo_virtual/prototipo_virtual.html", "protótipo virtual (python prototipo_virtual/gerar.py com o venv do cad, depois do cad/gerar.py)"),
                      ("fabricacao/maquete/maquete_completa.stl", "STL da maquete (python cad/gerar.py em Entregaveis/Maker.Lab)"),
                      ("campo/makerworld_link.txt", "URL pública do MakerWorld (uma linha com http) em campo/makerworld_link.txt"),
                      ],
        dicas={"campo/makerworld_link.txt": [
            "Subir no MakerWorld: `Entregaveis/Maker.Lab/fabricacao/maquete/maquete_completa.stl` + os prints de `Entregaveis/Maker.Lab/prototipo_virtual/prints/`.",
            "Texto pronto para colar: `Entregaveis/Maker.Lab/textos/makerworld.md`.",
            "Depois de publicar, gravar a URL (uma linha, http) em `Entregaveis/Maker.Lab/campo/makerworld_link.txt`.",
            "Atenção: a publicação pode passar por aprovação do MakerWorld; o enunciado manda criar a conta cedo."]},  # foto da maquete deixou de ser obrigatoria [DECIDIDO 2026-11-17]: impressão pelo aluno dispensada; o PDF usa os prints do protótipo virtual
        pede="1 PDF nas seções 5.1-5.5 com links clicáveis (MakerWorld, repositório). Arquivos de fabricação publicados no MakerWorld e também enviados pelo Teams; impressão pelo aluno dispensada pelo professor (2026-11-17): a entrega é o arquivo maquete_completa.stl; o Maker Lab imprime conforme a disponibilidade. Fonte: docs/oficial/Atividade Cidade Remodelada - Macker.docx.",
        checklist=["PDF abre; links do MakerWorld e do repositório clicam", "Prints do protótipo virtual (ou a foto da maquete) aparecem no PDF", "Zonari_Prototipo_Virtual.html abre por duplo clique e mostra a maquete", "maquete_completa.stl anexado para o professor imprimir", "Link do protótipo virtual hospedado abre sem login",
                   "maquete_completa.stl publicado no MakerWorld e enviado pelo Teams", "Links públicos durante a correção (até 1 semana após 19/11): MakerWorld, protótipo hospedado e repositório", "Repositório público com os arquivos de laser/impressão"]),
    "RPA": dict(
        nome="Robotic Process Automation", onde="Abertura da atividade no Teams (canal diferente das demais disciplinas)",
        links=["repo", "video"], zip="RPA_Zonari_RM553076.zip",  # zip do empacotar.py é extraído solto em Pre.Entrega/RPA (lista única de arquivos)
        pede=".zip com PDF + arquivos da automação (.xaml) + link do vídeo (até 3 min).",
        checklist=["Pasta compactada abre e traz relatorio.pdf, robo/ (.xaml), analise/, prints/ e link_video.txt",
                   "Vídeo de até 3 min mostra o robô rodando", "Prints do assessment e do Studio legíveis"]),
    "IA.Generativa": dict(
        nome="Generative AI for Engineering", onde="Portal da disciplina no ambiente virtual FIAP (vários envios permitidos; o repositório precisa estar PÚBLICO)",
        links=["repo"], arquivos=[], prazo="19/11/2026 23h59",
        pasta="Entregaveis/IA.Generativa",
        pede="Link do repositório GitHub com: modelo via API (escolha e configuração), engenharia de prompts, saída estruturada com tratamento de falhas, README (problema, arquitetura, exemplos de prompts e saídas, limitações, aspectos éticos) e evidências de execução. Sem PDF nem anexo.",
        checklist=["Modelo via API com escolha e configuração (README seção 3)", "Engenharia de prompts com contexto e instruções (seção 4)",
                   "Saída estruturada (JSON) e tratamento de falhas (seção 5)",
                   "README com problema, arquitetura, exemplos, limitações e aspectos éticos",
                   "Evidências: prints em evidencias/prints e testes em evidencias/testes.txt",
                   "Repositório PÚBLICO: abrir o link em janela anônima, sem login"]),
}


class Recusa(Exception):
    pass


def _url(arq: Path) -> str | None:
    """Primeira linha do arquivo se for http(s); senão None."""
    if not arq.is_file():
        return None
    linhas = arq.read_text(encoding="utf-8").strip().splitlines()
    return linhas[0].strip() if linhas and linhas[0].strip().startswith("http") else None


def _links(raiz: Path, d: dict, fonte: Path) -> dict:
    out = {}
    if "repo" in d["links"]:
        url = subprocess.run(["git", "remote", "get-url", "origin"], capture_output=True, text=True, cwd=raiz).stdout.strip()
        base = url.removesuffix(".git")
        if d.get("pasta"):  # a pasta nunca muda de lugar: link estável para a disciplina
            out["Repositório (pasta da disciplina, enviar este)"] = f"{base}/tree/main/{d['pasta']}"
        out["Repositório (raiz)" if not d.get("pasta") else "Repositório (raiz, alternativa)"] = base
    if "mvp" in d["links"]:
        out["MVP"] = re.search(r"https://\S+\.azurewebsites\.net", (raiz / "README.md").read_text(encoding="utf-8")).group(0)
    if "video" in d["links"]:
        out["Vídeo"] = _url(fonte / "video" / "link.txt") or "(cole a URL do vídeo antes de enviar)"
    if "proto" in d["links"]:  # fonte única: PROTO_URL do gerar.py do relatório
        out["Protótipo virtual hospedado (público, sem login)"] = re.search(r'PROTO_URL = "(\S+?)"', (fonte / "relatorio" / "gerar.py").read_text(encoding="utf-8")).group(1)
    if "makerworld" in d["links"]:
        out["MakerWorld"] = _url(fonte / "campo" / "makerworld_link.txt") or "(cole a URL do MakerWorld antes de enviar)"
    return out


def preparar(disc: str, raiz: Path = RAIZ, parcial: bool = False, reenvio: bool = False) -> Path:
    if disc not in DISCIPLINAS:
        raise Recusa(f"disciplina desconhecida '{disc}'. Use: {', '.join(DISCIPLINAS)}")
    d = DISCIPLINAS[disc]
    fonte, destino = raiz / "Entregaveis" / disc, raiz / "Pre.Entrega" / disc
    if (raiz / "Entregue" / disc).exists() and not reenvio:
        raise Recusa(f"{disc} já está em Entregue/; só o dono move de lá (reenvio: --reenvio gera Pre.Entrega sem tocar em Entregue/)")
    if d.get("bloqueio"):
        raise Recusa(f"{disc} não pode ser empacotada: {d['bloqueio']}")
    faltas, blocos = [], []
    for p, msg in d.get("obrigatorios", []):
        ok = _url(fonte / p) if p.endswith(".txt") else (fonte / p).exists()
        if not ok:
            faltas.append(msg)
            blocos.append(f"- {msg}" + "".join(f"\n  - {x}" for x in d.get("dicas", {}).get(p, [])))
    zip_origem = None
    if d.get("zip"):  # RPA: o empacotador da disciplina valida PDF, vídeo e prints
        r = subprocess.run([sys.executable, str(fonte / "empacotar.py")], capture_output=True, text=True, cwd=fonte) \
            if (fonte / "empacotar.py").exists() else None
        if r is None or r.returncode:
            faltas.append((r.stdout.strip() or r.stderr.strip()) if r else "Entregaveis/RPA/empacotar.py ausente")
            blocos.append(f"- {faltas[-1]}")
        zip_origem = fonte / "dist" / d["zip"]
    if faltas and not parcial:
        raise Recusa(f"{disc} não pode ser empacotada, falta:\n  - " + "\n  - ".join(faltas))
    links = _links(raiz, d, fonte)
    if destino.exists():
        shutil.rmtree(destino)
    destino.mkdir(parents=True)
    enviar = [(fonte / o, n) for o, n in d.get("arquivos", [])]
    enviar = [(s, n) for s, n in enviar if not parcial or s.exists()]  # parcial: o que falta vai no bloco FALTA
    nomes = [n for _, n in enviar]
    for src, nome in enviar:
        shutil.copy2(src, destino / nome)
    if zip_origem and zip_origem.exists():
        with zipfile.ZipFile(zip_origem) as z:
            z.extractall(destino)
            nomes += sorted({(n.split("/")[0] + "/") if "/" in n else n for n in z.namelist()})
    falta = ["> # FALTA ANTES DE ENVIAR", ">", *(f"> {l}" for b in blocos for l in b.splitlines()), ">",
             f"> Depois de resolver, rode de novo sem --parcial: `python scripts/preparar_entrega.py {disc}`", ""] if faltas else []
    linhas = [*falta, f"Compacte `Pre.Entrega/{disc}/` e envie: {d['onde']}", "", f"# Entrega: {d['nome']}", "",
              f"Gerado por `python scripts/preparar_entrega.py {disc}`. Não edite à mão: rode de novo.", "",
              "## O que enviar", *(f"- `{n}`" for n in nomes), *([] if nomes else ["- Nenhum arquivo: só os links abaixo"]), "", f"O enunciado pede: {d['pede']}", "",
              f"## Onde\n{d['onde']}", f"\n## Prazo\n{d.get('prazo', PRAZO)}", "",
              "## Links para colar",
              *(f"- {k}: {v}" for k, v in links.items()), "", "## Checklist de revisão",
              *(f"- [ ] {c}" for c in d["checklist"]), "- [ ] Enviado no prazo e conferido no portal",
              f"- [ ] Depois de enviar: mover esta pasta para `Entregue/{disc}/` (só o dono)", ""]
    doc = raiz / "docs" / "entregas" / f"{disc}.md"
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text("\n".join(linhas), encoding="utf-8")
    return destino


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        sys.exit("uso: python scripts/preparar_entrega.py <Disciplina> [--parcial] [--reenvio]  (" + ", ".join(DISCIPLINAS) + ")")
    try:
        print(f"Pacote em {preparar(args[0], parcial='--parcial' in sys.argv, reenvio='--reenvio' in sys.argv).relative_to(RAIZ).as_posix()}")
        print(f"Checklist em docs/entregas/{args[0]}.md")
    except Recusa as e:
        sys.exit(f"RECUSADO: {e}")
