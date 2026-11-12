"""ORIGINAL: totem metalico retangular oco chumbado no piso (topo aberto, sem flange), com folha de horarios e icones oficiais na face frontal (+X)."""
import parametros as p
from geom import D, box, cyl

XF_TOTEM = p.TOTEM_P / 2          # face frontal
COR_TOTEM, COR_FOLHA, COR_CAD, COR_BUS = "#6b4a36", "#f4f1ea", "#1f5fbf", "#f08a1c"


def totem():
    e = p.TOTEM_PAREDE
    ext = box((p.TOTEM_P, p.TOTEM_L, p.TOTEM_A), c=(0, 0, p.TOTEM_A / 2))
    return D(ext, box((p.TOTEM_P - 2 * e, p.TOTEM_L - 2 * e, p.TOTEM_A), c=(0, 0, p.TOTEM_A / 2 + e)))   # oco, aberto no topo


def _placa(w, z0, z1):
    return box((p.ICONE_E, w, z1 - z0), c=(XF_TOTEM + p.ICONE_E / 2, 0, (z0 + z1) / 2))


def original_partes():
    return {"totem": (totem(), COR_TOTEM),
            "folha_horarios": (_placa(p.FOLHA_L, p.FOLHA_Z0, p.FOLHA_Z1), COR_FOLHA),
            "icone_cadeirante": (_placa(p.CAD_LADO, p.CAD_C - p.CAD_LADO / 2, p.CAD_C + p.CAD_LADO / 2), COR_CAD),
            "icone_onibus": (cyl(p.BUS_D / 2, p.ICONE_E, c=(XF_TOTEM + p.ICONE_E / 2, 0, p.BUS_C), axis="x", n=64), COR_BUS)}
