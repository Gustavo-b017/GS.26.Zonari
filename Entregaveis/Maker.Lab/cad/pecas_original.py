"""ORIGINAL: trecho de poste + placa de parada SPTrans com fixacao por fitas de aco."""
import parametros as p
from geom import U, D, box, cyl


def poste():
    h = p.POSTE_Z1 - p.POSTE_Z0
    return cyl(p.POSTE_R, h, c=(0, 0, p.POSTE_Z0 + h / 2), n=64)


def placa():
    return box((p.PLACA_E, p.PLACA_L, p.PLACA_A), c=(p.PLACA_X0 + p.PLACA_E / 2, 0, p.Z_PLACA0 + p.PLACA_A / 2))


def fixacao():
    """Duas fitas de aco em volta do poste + calcos que seguram a placa."""
    partes = []
    for zc in (p.Z_PLACA0 + p.FITA_RECUO, p.Z_PLACA1 - p.FITA_RECUO):
        fita = D(cyl(p.POSTE_R + p.FITA_E, p.FITA_L, c=(0, 0, zc), n=64), cyl(p.POSTE_R, p.FITA_L + 2, c=(0, 0, zc), n=64))
        x0 = p.POSTE_R
        calco = box((p.PLACA_X0 - x0, p.CALCO_Y, p.FITA_L), c=((p.PLACA_X0 + x0) / 2, 0, zc))
        partes.append(U(fita, calco))
    return U(*partes)


COR_POSTE, COR_PLACA, COR_FITA = "#b9bcc1", "#c8312b", "#6b6f76"


def original_partes():
    return {"poste": (poste(), COR_POSTE), "placa": (placa(), COR_PLACA), "fixacao": (fixacao(), COR_FITA)}
