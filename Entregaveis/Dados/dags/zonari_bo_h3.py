"""DAG zonari_bo_h3: SSP-SP (BOs) + relatos fictícios -> raw -> bronze -> silver -> gold -> qualidade -> exportar -> exportar_app.
Tasks finas que chamam o pacote zonari_dados. Linear de propósito: o DuckDB admite um único escritor por vez."""
import os
from datetime import datetime, timedelta
from pathlib import Path

from airflow.decorators import dag, task
from airflow.models.param import Param
from airflow.operators.python import get_current_context


def _aplicar_params() -> None:
    p = get_current_context()["params"]
    os.environ["ZONARI_FONTE"] = p["fonte"]
    os.environ["ZONARI_SSP_ANOS"] = str(p["anos"])


@dag(
    dag_id="zonari_bo_h3",
    schedule="@monthly",  # a SSP atualiza os xlsx todo mês; continua disparável à mão, com params
    start_date=datetime(2026, 11, 1),  # 1º run agendado em 2026-12-01 (sem run retroativo ao ligar a DAG)
    catchup=False,
    max_active_runs=1,  # DuckDB: um escritor por vez (a raw_ssp recria o banco)
    default_args={"retries": 1, "retry_delay": timedelta(minutes=2)},  # o portal da SSP derruba conexões às vezes
    tags=["zonari", "dados", "ssp", "h3"],
    params={
        "fonte": Param(os.environ.get("ZONARI_FONTE", "ssp"), enum=["ssp", "amostra"]),
        "anos": Param(os.environ.get("ZONARI_SSP_ANOS", "todos"), type="string", description="'todos' (índice da SSP) ou anos separados por vírgula"),
    },
)
def zonari_bo_h3():
    @task
    def extrair() -> list[str]:
        _aplicar_params()
        from zonari_dados import extrair as m
        return [str(p) for p in m.arquivos_fonte()]

    @task
    def raw_ssp(arquivos: list[str]) -> dict:
        _aplicar_params()
        from zonari_dados import raw
        return raw.carregar_ssp([Path(a) for a in arquivos])

    @task
    def raw_relatos() -> dict:
        _aplicar_params()
        from zonari_dados import raw
        return raw.carregar_relatos()

    @task
    def bronze() -> dict:
        _aplicar_params()
        from zonari_dados import bronze as m
        return m.transformar()

    @task
    def silver() -> dict:
        _aplicar_params()
        from zonari_dados import silver as m
        return m.transformar()

    @task
    def gold() -> dict:
        _aplicar_params()
        from zonari_dados import gold as m
        return m.construir()

    @task
    def qualidade() -> dict:
        _aplicar_params()
        from zonari_dados import qualidade as m
        return m.gerar()["contagens"]

    @task
    def exportar() -> list[str]:
        _aplicar_params()
        from zonari_dados import exportar as m
        return m.exportar()

    @task
    def exportar_app() -> str:
        _aplicar_params()
        from zonari_dados import exportar as m
        return m.exportar_app()

    arq = extrair()
    r1 = raw_ssp(arq)
    r2 = raw_relatos()
    r1 >> r2 >> bronze() >> silver() >> gold() >> qualidade() >> exportar() >> exportar_app()


zonari_bo_h3()
