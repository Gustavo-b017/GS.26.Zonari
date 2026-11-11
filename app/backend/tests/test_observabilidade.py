import sys
from unittest.mock import MagicMock

from zonari_api.compartilhado import observabilidade

CADEIA = "InstrumentationKey=00000000-0000-0000-0000-000000000000;IngestionEndpoint=https://exemplo.invalid/"


def test_sem_connection_string_nao_importa_pacote(monkeypatch):
    monkeypatch.delenv(observabilidade.CHAVE_ENV, raising=False)
    monkeypatch.delitem(sys.modules, "azure.monitor.opentelemetry", raising=False)

    assert observabilidade.ativar() is False
    assert "azure.monitor.opentelemetry" not in sys.modules


def test_com_connection_string_configura_azure_monitor(monkeypatch):
    fake = MagicMock()
    monkeypatch.setitem(sys.modules, "azure.monitor.opentelemetry", fake)
    monkeypatch.setenv(observabilidade.CHAVE_ENV, CADEIA)

    assert observabilidade.ativar() is True
    fake.configure_azure_monitor.assert_called_once_with(connection_string=CADEIA)
