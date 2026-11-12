"""Regera TUDO (STL, DXF, SVG, PNG) a partir de parametros.py:  python gerar.py"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import cotas2d
import exportar
import laser
import leiame
import montagem
import render3d
import render_expl
import render_fab
import render_kit
from pecas_original import original_partes

RAIZ = Path(__file__).resolve().parent.parent
STL, LASER, REND = RAIZ / "fabricacao" / "impressao_3d", RAIZ / "fabricacao" / "laser", RAIZ / "renders"


def verificar(red):
    """Alturas do redesign: unidade superior >= 2,4 m (incluindo o espelho), tela abaixo da placa."""
    zmin = min(m.bounds[0][2] for k, (m, _) in red.items() if k.startswith("sup/") and "abracadeira" not in k)
    assert zmin >= 2400.0, f"unidade superior chega a {zmin:.0f} mm"
    ztela = max(m.bounds[1][2] for k, (m, _) in red.items() if k.startswith("leit/"))
    assert ztela < red["placa"][0].bounds[0][2], "unidade de leitura colide com a placa"
    print(f"alturas: tela topo {ztela:.0f} | placa {red['placa'][0].bounds[0][2]:.0f} | unidade superior desde {zmin:.0f} mm")


def main():
    t0 = time.time()
    for d in (STL, LASER, REND):
        d.mkdir(parents=True, exist_ok=True)
    locais = montagem.pecas_locais()
    stl = exportar.exportar_stl(montagem.impressao(locais), STL)
    print("STL ok:", len(stl))
    lz = laser.gerar_laser(LASER)
    leiame.leia_me(stl, lz, RAIZ / "fabricacao")
    print("laser ok:", len(lz))
    orig, red = original_partes(), montagem.redesign_partes(locais)
    verificar(red)
    render3d.renders(orig, red, REND)
    render_expl.explodida(locais, REND)
    render_kit.kit_minimo(REND)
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
