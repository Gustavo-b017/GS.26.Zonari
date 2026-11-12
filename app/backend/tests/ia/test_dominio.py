from datetime import datetime, timedelta

from zonari_api.ia import dominio


def test_bos_mensal_minimo_1_e_categorias_agrupadas():
    r = dominio.bos_para_ia(30, {"furto": 24, "roubo": 3, "contra_pessoa": 1, "outros": 2, "x": 0})
    assert r == {"total_30d": 2, "por_categoria": {"furto": 2, "roubo": 1, "outro": 2}}
    assert dominio.bos_para_ia(0, {})["total_30d"] == 0


def test_relatos_mais_novos_primeiro_e_limite():
    pontos = [{"id": i, "tipo": "outro", "descricao": None, "confirmacoes": 0} for i in range(1, 30)]
    r = dominio.relatos_para_ia(pontos)
    assert len(r) == dominio.MAX_RELATOS and r[0]["id"] == "p29" and r[0]["texto"] == "Outro"


def test_cache_vale():
    t = datetime(2026, 1, 1)
    assert dominio.cache_vale(t, (1,), (1,), t + timedelta(hours=23))
    assert not dominio.cache_vale(t, (1,), (1,), t + timedelta(hours=24))
    assert not dominio.cache_vale(t, (1,), (1, 2), t)
