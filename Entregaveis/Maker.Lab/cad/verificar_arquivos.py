"""Integridade dos arquivos de fabricacao: STL estanque, DXF abre e com contornos fechados, SVG XML valido."""
import xml.etree.ElementTree as ET
from pathlib import Path

import ezdxf
import trimesh


def verificar(arquivos):
    """arquivos: caminhos .stl/.dxf/.svg. Falha no primeiro problema; devolve a contagem por tipo."""
    n = {"stl": 0, "dxf": 0, "svg": 0}
    for a in map(Path, arquivos):
        ext = a.suffix[1:]
        if ext not in n:
            continue
        if ext == "stl":
            m = trimesh.load(a)
            assert m.is_watertight and m.is_winding_consistent and m.volume > 0, f"{a.name}: STL nao estanque"
        elif ext == "dxf":
            msp = ezdxf.readfile(a).modelspace()
            abertos = [e for e in msp.query("LWPOLYLINE") if not e.closed]
            assert not abertos and len(msp) > 0, f"{a.name}: {len(abertos)} contorno(s) aberto(s) ou DXF vazio"
        elif ext == "svg":
            assert ET.parse(a).getroot().tag.endswith("svg"), f"{a.name}: SVG invalido"
        n[ext] += 1
    return n
