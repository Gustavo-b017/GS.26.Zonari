"""CLI: roda a mesma cadeia da DAG sem Airflow.  python -m zonari_dados [etapa ...]  (padrão: todas)"""
import sys

from . import bronze, config, exportar, extrair, gold, qualidade, raw, silver

ETAPAS = ["extrair", "raw", "bronze", "silver", "gold", "qualidade", "exportar", "exportar_app"]


def main(etapas: list[str]) -> None:
    for e in etapas or ETAPAS:
        print(f"== {e} (fonte={config.fonte()})")
        if e == "extrair":
            extrair.arquivos_fonte()
        elif e == "raw":
            print(raw.carregar_ssp(extrair.arquivos_fonte()), raw.carregar_relatos())
        elif e == "bronze":
            print(bronze.transformar())
        elif e == "silver":
            print(silver.transformar())
        elif e == "gold":
            print(gold.construir())
        elif e == "qualidade":
            qualidade.gerar()
        elif e == "exportar":
            exportar.exportar()
        elif e == "exportar_app":
            exportar.exportar_app()
        else:
            sys.exit(f"etapa desconhecida: {e} (use {ETAPAS})")


if __name__ == "__main__":
    main(sys.argv[1:])
