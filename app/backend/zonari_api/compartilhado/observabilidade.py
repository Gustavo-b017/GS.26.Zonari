"""Telemetria para o Azure Application Insights. Ligada só com APPLICATIONINSIGHTS_CONNECTION_STRING.

Instrumentação padrão do pacote (requests, FastAPI, exceções). Captura de headers e corpo fica desligada.
"""
import os

CHAVE_ENV = "APPLICATIONINSIGHTS_CONNECTION_STRING"


def ativar() -> bool:
    """Liga o OpenTelemetry → Application Insights. Sem a env é no-op e não importa o pacote."""
    cadeia = os.getenv(CHAVE_ENV, "")
    if not cadeia:
        return False
    # ponytail: import tardio, o pacote Azure não pesa nos testes nem em dev sem a env.
    from azure.monitor.opentelemetry import configure_azure_monitor

    configure_azure_monitor(connection_string=cadeia)
    return True
