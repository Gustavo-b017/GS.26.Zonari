"""Verificacao de encaixe do KIT MINIMO: le o DXF do painel e o STL da moldura JA EXPORTADOS (o que vai para o laboratorio),
mede e confere folga, furos coaxiais, janela x gravacao, profundidade do rebaixo e comprimento do parafuso.
Falha (AssertionError) com mensagem clara; devolve o relatorio (lista de linhas)."""
import math

import ezdxf
import numpy as np
import trimesh
from ezdxf import bbox
from shapely.geometry import Point, Polygon

import parametros as p

CABECA_DK_MAX = 6.72   # cabeca M3 escareada ISO 10642: dk 6,0 a 6,72


def _loops(m, z):
    """Contornos (Polygon, plano XY do STL) da secao horizontal da malha em z."""
    sec = m.section(plane_origin=(0, 0, z), plane_normal=(0, 0, 1))
    return [Polygon(l[:, :2]) for l in sec.discrete if len(l) > 3]


def _d(g):
    return 2 * math.sqrt(g.area / math.pi)


def medir_moldura(m):
    """STL com o piso na mesa (z=0 frente, +z = tras). STL y = largura (Y local), STL x = altura (Z local).
    Posicoes saem relativas ao centro do rebaixo, no sistema do painel: (dx, dy) = (STL y, STL x)."""
    assert sum(c.area > 1e-3 for c in m.split(only_watertight=False)) == 1, "moldura com mais de um corpo (parte solta: faltou ponte no alivio do piso)"
    zmax = m.bounds[1][2]
    zc = m.triangles_center[:, 2]
    f = (m.face_normals[:, 2] > 0.99) & (np.abs(zc - zmax) > 0.05)
    zs = np.round(zc[f], 2)
    area = {z: m.area_faces[f][zs == z].sum() for z in np.unique(zs)}
    z_piso = max(area, key=area.get)                                          # face de tras do piso = fundo do rebaixo
    reb = sorted(_loops(m, (z_piso + zmax) / 2), key=lambda g: -g.area)[1]    # [0] contorno externo, [1] rebaixo
    cx, cy = reb.centroid.x, reb.centroid.y
    pl = _loops(m, z_piso - 0.2)                                              # parte reta do furo (acima do escareado)
    furos = [g for g in pl if g.area < 30 and 3.0 < _d(g) < 3.8]
    jan = next(g for g in pl if g.contains(Point(cx, cy)))                    # a abertura que contem o centro = janela
    esc = [g for g in _loops(m, 0.05) if g.area < 60]
    return {"piso": z_piso, "prof": zmax - z_piso, "reb_w": reb.bounds[3] - reb.bounds[1], "reb_h": reb.bounds[2] - reb.bounds[0],
            "furos": [(g.centroid.y - cy, g.centroid.x - cx, _d(g)) for g in furos],
            "janela": (jan.bounds[3] - jan.bounds[1], jan.bounds[2] - jan.bounds[0], jan.centroid.y - cy, jan.centroid.x - cx),
            "esc_d": max(_d(g) for g in esc) + 0.1 if esc else 0.0}


def medir_painel(dxf):
    """DXF do painel: contorno (CORTE), furos (CIRCLE em CORTE), caixa da gravacao; posicoes relativas ao centro do contorno."""
    msp = ezdxf.readfile(dxf).modelspace()
    corte = [e for e in msp.query("LWPOLYLINE") if e.dxf.layer == "CORTE"]
    assert len(corte) == 1, "painel deve ter 1 contorno de corte"
    bb = bbox.extents([corte[0]])
    c = ((bb.extmin.x + bb.extmax.x) / 2, (bb.extmin.y + bb.extmax.y) / 2)
    furos = [(e.dxf.center.x - c[0], e.dxf.center.y - c[1], 2 * e.dxf.radius) for e in msp.query("CIRCLE") if e.dxf.layer == "CORTE"]
    g = bbox.extents([e for e in msp if e.dxf.layer == "GRAVACAO"])
    return {"w": bb.extmax.x - bb.extmin.x, "h": bb.extmax.y - bb.extmin.y, "furos": furos,
            "grav": (g.extmin.x - c[0], g.extmin.y - c[1], g.extmax.x - c[0], g.extmax.y - c[1])}


def verificar(stl, dxf):
    """Confere o kit (STL da moldura + DXF do painel); devolve as linhas do relatorio."""
    M, P = medir_moldura(trimesh.load(stl)), medir_painel(dxf)
    r = ["VERIFICACAO DE ENCAIXE (painel_frontal_tela.dxf x moldura_display.stl, medidos nos arquivos exportados)"]
    # 1) folga por lado: o kerf REDUZ o painel (e alarga os furos)
    gaps = {k: ((M["reb_w"] - (P["w"] - k)) / 2, (M["reb_h"] - (P["h"] - k)) / 2) for k in (0.0, p.KERF_LASER, *p.KERF_FAIXA)}
    for k, g in gaps.items():
        assert all(p.FOLGA_LADO[0] - 0.005 <= v <= p.FOLGA_LADO[1] + 0.005 for v in g), \
            f"folga por lado {g[0]:.3f} x {g[1]:.3f} mm com kerf {k} fora de {p.FOLGA_LADO}: ajustar FOLGA em cad/parametros.py"
    kmin, kmax = p.KERF_FAIXA
    r.append(f"  rebaixo {M['reb_w']:.2f} x {M['reb_h']:.2f} | painel {P['w']:.2f} x {P['h']:.2f} | folga/lado {gaps[0.0][0]:.3f} (kerf 0), "
             f"{gaps[p.KERF_LASER][0]:.3f} (kerf {p.KERF_LASER}), {gaps[kmin][0]:.3f}-{gaps[kmax][0]:.3f} (kerf {kmin}-{kmax}): OK (aceito {p.FOLGA_LADO[0]}-{p.FOLGA_LADO[1]})")
    # 2) furos coaxiais (centros relativos ao centro do rebaixo / do painel)
    assert len(M["furos"]) == len(P["furos"]) == 4, f"furos: moldura {len(M['furos'])}, painel {len(P['furos'])} (esperado 4)"
    erro = max(min(math.hypot(a - c, b - d) for c, d, _ in P["furos"]) for a, b, _ in M["furos"])
    assert erro <= p.TOL_COAXIAL, f"furos desalinhados {erro:.3f} mm (> {p.TOL_COAXIAL}): conferir PINO_DY/PINO_DZ"
    dm, dp = np.mean([f[2] for f in M["furos"]]), np.mean([f[2] for f in P["furos"]])
    r.append(f"  furos: 4 coaxiais, erro max {erro:.3f} mm (tol {p.TOL_COAXIAL}) | diam  painel {dp:.2f} (+kerf) | diam  moldura {dm:.2f} (malha facetada; nominal {p.M3_FURO})")
    # 3) o M3 ainda passa com o painel encostado num lado do rebaixo e o furo impresso encolhido
    r1, r2 = (p.M3_FURO - p.FURO_FDM_ENC) / 2, (p.M3_FURO + kmax) / 2
    sobra = (r1 - p.M3_ROSCA / 2) + (r2 - p.M3_ROSCA / 2) - gaps[kmax][0]
    assert sobra >= 0, f"M3 nao passa se o painel encostar num lado (falta {-sobra:.2f} mm): aumentar M3_FURO ou reduzir FOLGA"
    r.append(f"  passagem M3 no pior caso (painel encostado num lado, furo impresso -{p.FURO_FDM_ENC}, kerf {kmax}): sobra {sobra:.2f} mm")
    # 4) janela cobre a gravacao (margem >= 0,3 mm: tolerancia de impressao da janela)
    jw, jh, jx, jy = M["janela"]
    x0, y0, x1, y1 = P["grav"]
    mar = min(x0 - (jx - jw / 2), (jx + jw / 2) - x1, y0 - (jy - jh / 2), (jy + jh / 2) - y1)
    assert mar >= 0.3, f"gravacao toca/passa da janela (margem {mar:.2f} mm < 0,3): a moldura cortaria a tela"
    r.append(f"  janela {jw:.2f} x {jh:.2f} cobre a gravacao {x1 - x0:.1f} x {y1 - y0:.1f}: margem minima {mar:.2f} mm")
    # 5) profundidade do rebaixo, escareado, parafuso
    assert M["prof"] >= p.LASER_E, f"rebaixo {M['prof']:.2f} mm < chapa {p.LASER_E} mm"
    r.append(f"  rebaixo {M['prof']:.2f} mm >= chapa {p.LASER_E} mm (folga {p.FOLGA} + labio {p.MOLD_LABIO} sobram) | piso {M['piso']:.2f} mm | moldura em 1 corpo")
    saliente = max(0.0, (CABECA_DK_MAX - M["esc_d"]) / 2)
    assert M["esc_d"] >= 6.0 and saliente <= 0.2, f"escareado diam {M['esc_d']:.2f} nao acomoda a cabeca M3 (dk 6,0-{CABECA_DK_MAX})"
    pilha = M["piso"] + p.LASER_E + p.M3_ARRUELA_E + p.M3_PORCA_H
    assert pilha + 1.0 <= p.PARAFUSO_L <= pilha + 4.0, f"M3x{p.PARAFUSO_L:.0f} inadequado: pilha {pilha:.1f} mm (precisa 1 a 4 mm de rosca sobrando)"
    r.append(f"  escareado diam {M['esc_d']:.1f} a 90 graus: cabeca M3 escareada rente (saliente <= {saliente:.2f} mm) | M3x{p.PARAFUSO_L:.0f}: pilha {pilha:.1f} mm, rosca sobra {p.PARAFUSO_L - pilha:.1f} mm")
    return r
