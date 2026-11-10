import cv2
import pytest

from pipeline.executar import processar


@pytest.mark.parametrize("empresa", ["enel", "sabesp", "claro"])
def test_ponta_a_ponta(mini_dataset, empresa):
    pasta, gab = mini_dataset
    g = gab[empresa]
    r = processar(cv2.imread(str(pasta / g["arquivo"])))
    assert r["empresa"] == empresa
    e, ref = r["endereco_titular"], g["titular"]
    assert (e["logradouro"], e["numero"], e["cep"]) == (ref["logradouro"], ref["numero"], ref["cep"])
    assert e["uf"] == "SP" and r["cep_consistente"] and r["erros_validacao"] == []
    assert r["candidatos"][0]["score"] > r["candidatos"][1]["score"]  # titular > sede/agência/central
