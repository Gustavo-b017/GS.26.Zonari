from datetime import datetime, timedelta, timezone

from pydantic import BaseModel

from zonari_api.compartilhado.tempo import DataUTC, iso_utc


class _Modelo(BaseModel):
    d: DataUTC


def test_naive_vira_utc_com_fuso():
    assert _Modelo(d=datetime(2026, 11, 13, 18, 26, 9)).model_dump(mode="json") == {"d": "2026-11-13T18:26:09+00:00"}


def test_aware_converte_para_utc():
    sao_paulo = timezone(timedelta(hours=-3))
    assert iso_utc(datetime(2026, 11, 13, 15, 26, 9, tzinfo=sao_paulo)) == "2026-11-13T18:26:09+00:00"
