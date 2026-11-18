"""Rodar: python scripts/test_preparar_entrega.py  (ou python -m pytest scripts)."""
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from preparar_entrega import Recusa, preparar


def _recusa(disc, raiz):
    try:
        preparar(disc, raiz)
    except Recusa as e:
        return str(e)
    raise AssertionError(f"{disc} deveria ser recusada")


def test_recusas():
    with tempfile.TemporaryDirectory() as t:
        raiz = Path(t)
        (raiz / "Entregaveis" / "Dados").mkdir(parents=True)
        assert "PDF" in _recusa("Dados", raiz)  # artefato faltando
        assert not (raiz / "Pre.Entrega").exists()  # nada parcial
        (raiz / "Entregue" / "Dados").mkdir(parents=True)
        assert "Entregue" in _recusa("Dados", raiz)
        assert "desconhecida" in _recusa("Xis", raiz)
        assert not (raiz / "Pre.Entrega").exists()


def test_genai_gera_pacote_so_com_links():
    with tempfile.TemporaryDirectory() as t:
        raiz = Path(t)
        (raiz / "Entregaveis" / "IA.Generativa").mkdir(parents=True)
        subprocess.run(["git", "init", "-q"], cwd=raiz, check=True)
        subprocess.run(["git", "remote", "add", "origin", "https://github.com/x/y.git"], cwd=raiz, check=True)
        preparar("IA.Generativa", raiz)
        txt = (raiz / "docs" / "entregas" / "IA.Generativa.md").read_text(encoding="utf-8")
        assert "https://github.com/x/y/tree/main/Entregaveis/IA.Generativa" in txt and "PÚBLICO" in txt
        assert "19/11/2026 23h59" in txt and not list((raiz / "Pre.Entrega" / "IA.Generativa").glob("*.pdf"))


def test_parcial_gera_com_bloco_falta():
    with tempfile.TemporaryDirectory() as t:
        raiz = Path(t)
        (raiz / "Entregaveis" / "Dados").mkdir(parents=True)
        assert "PDF" in _recusa("Dados", raiz)  # sem a flag continua recusando
        pacote = preparar("Dados", raiz, parcial=True)
        txt = (raiz / "docs" / "entregas" / "Dados.md").read_text(encoding="utf-8")
        assert txt.startswith("> # FALTA ANTES DE ENVIAR") and "sem --parcial" in txt and "Compacte `Pre.Entrega/Dados/`" in txt
        assert not list(pacote.rglob("*.md"))  # pacote sem nenhum .md (ENTREGA mora em docs/entregas)


def test_reenvio_ignora_entregue_sem_tocar():
    with tempfile.TemporaryDirectory() as t:
        raiz = Path(t)
        (raiz / "Entregaveis" / "Dados" / "relatorio").mkdir(parents=True)
        (raiz / "Entregaveis" / "Dados" / "relatorio" / "relatorio.pdf").write_bytes(b"%PDF")
        (raiz / "Entregue" / "Dados").mkdir(parents=True)
        (raiz / "Entregue" / "Dados" / "velho.txt").write_text("x")
        assert "Entregue" in _recusa("Dados", raiz)
        pacote = preparar("Dados", raiz, reenvio=True)
        assert (pacote / "Zonari_Dados.pdf").exists() and not list(pacote.rglob("*.md"))
        assert [p.name for p in (raiz / "Entregue" / "Dados").iterdir()] == ["velho.txt"]


if __name__ == "__main__":
    test_recusas()
    test_parcial_gera_com_bloco_falta()
    test_genai_gera_pacote_so_com_links()
    test_reenvio_ignora_entregue_sem_tocar()
    print("ok")
