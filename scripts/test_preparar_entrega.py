"""Rodar: python scripts/test_preparar_entrega.py  (ou python -m pytest scripts)."""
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
        assert "indefinida" in _recusa("IA.Generativa", raiz)
        assert "desconhecida" in _recusa("Xis", raiz)
        assert not (raiz / "Pre.Entrega").exists()


if __name__ == "__main__":
    test_recusas()
    print("ok")
