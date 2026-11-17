"""Regera TUDO (STL, DXF, SVG, PNG) a partir de parametros.py:  python gerar.py"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import cotas2d
import exportar
import laser
import leiame
import teste_encaixe
import verificar_arquivos
import verificar_encaixe
import verificar_totem
import parametros as p
import montagem
import render3d
import render_expl
import render_fab
import folha
import render_dxf
import maquete
import maquete_cores
import render_maquete
import verificar_maquete
from laser_io import salvar
from pecas_original import original_partes

RAIZ = Path(__file__).resolve().parent.parent
STL, LASER, REND = RAIZ / "fabricacao" / "impressao_3d", RAIZ / "fabricacao" / "laser", RAIZ / "renders"


def verificar(red, lz):
    """Alturas do redesign (sem as chapas de fixacao); zonas, furos e mesas via verificar_totem."""
    zmin = min(m.bounds[0][2] for k, (m, _) in red.items() if k.startswith("sup/") and "chapa_vertical" not in k and k != "sup/barras")
    zl = [m.bounds[1][2] for k, (m, _) in red.items() if k.startswith("leit/")]
    print(f"alturas: tela centro {p.Z_TELA_C:.0f} | topo da leitura {max(zl):.0f} | unidade superior desde {zmin:.0f} mm | totem {p.TOTEM_A:.0f}")
    print(verificar_totem.verificar(red, lz))


def main():
    t0 = time.time()
    for d in (STL, LASER, REND):
        d.mkdir(parents=True, exist_ok=True)
    locais = montagem.pecas_locais()
    imp = montagem.impressao(locais)
    stl = exportar.exportar_stl(imp, STL)
    print("STL ok:", len(stl))
    lz = laser.gerar_laser(LASER)
    lt = salvar("teste_encaixe", teste_encaixe.painel_teste(), LASER)
    print("laser ok:", len(lz) + 1)
    print(chr(10).join(verificar_encaixe.verificar(STL / "moldura_display.stl", LASER / "painel_frontal_tela.dxf")))
    leiame.leia_me(stl, lz, lt, RAIZ / "fabricacao")
    res = maquete.gerar(RAIZ)
    print(verificar_maquete.verificar(res))
    print(maquete_cores.verificar(maquete_cores.gerar(RAIZ / "prototipo_virtual").parent))
    print("arquivos verificados:", verificar_arquivos.verificar([*res["pasta"].glob("*"), *STL.glob("*.stl"), *LASER.glob("*")]))
    orig, red = original_partes(), montagem.redesign_partes(locais)
    verificar(red, lz)
    render3d.renders(orig, red, REND)
    render_expl.explodida(locais, REND)
    render_maquete.renders(res, REND)
    render_dxf.dxf_png(res["pasta"] / "teste_encaixe_maq.dxf", REND / "maquete_teste_dxf.png")
    folha.gerar(RAIZ / "fabricacao" / "folha_fabricacao.pdf", REND, res, maquete.tempos(res))
    lim = cotas2d.lims([orig, red])
    cotas2d.gerar(orig, "original", False, lim, REND)
    cotas2d.gerar(red, "redesign", True, lim, REND)
    render_fab.prancha(montagem.impressao(locais), laser.pecas_itens(), REND)
    print(f"PNG ok. {time.time() - t0:.0f}s")
    for n, e, v in stl:
        print(f"  {n:26s} {e[0]:6.1f} x {e[1]:6.1f} x {e[2]:6.1f}")
    for n, d in lz.items():
        print(f"  {n:26s} {d['w']:6.1f} x {d['h']:6.1f} (escala {d['escala']:.2f}, girou={d['girou']})")


if __name__ == "__main__":
    main()
