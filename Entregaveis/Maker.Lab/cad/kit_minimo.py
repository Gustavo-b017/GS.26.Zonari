"""Monta fabricacao/kit_minimo/: copia os arquivos do kit (+ teste), exporta 3MF e escreve o LEIA-ME para o laboratorio."""
import shutil

import kit_leiame

LASER_KIT = ("painel_frontal_tela", "placa_rota", "teste_encaixe")


def montar(raiz, impressao, stl, lz, lt, lp):
    """impressao: nome -> mesh orientado; stl: lista (nome, extents, cm3) de exportar_stl; lz/lp/lt: metricas do painel, da placa de rota e do teste."""
    pasta = raiz / "fabricacao" / "kit_minimo"
    shutil.rmtree(pasta, ignore_errors=True)
    pasta.mkdir(parents=True)
    for n in ("moldura_display", "teste_encaixe"):
        shutil.copy(raiz / "fabricacao" / "impressao_3d" / f"{n}.stl", pasta)
    for n in LASER_KIT:
        for ext in ("dxf", "svg"):
            shutil.copy(raiz / "fabricacao" / "laser" / f"{n}.{ext}", pasta)
    impressao["moldura_display"].export(pasta / "moldura_display.3mf")
    s3 = {n: (e, v) for n, e, v in stl}
    (pasta / "LEIA-ME.txt").write_text(kit_leiame.texto(s3, lz, lt, lp), encoding="utf-8")
    return pasta
