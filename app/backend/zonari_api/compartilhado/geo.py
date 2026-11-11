"""Índice H3 usado por todos os contextos (resolução 9, São Paulo)."""
import h3

H3_RES = 9


def celula(lat: float, lng: float) -> str:
    return h3.latlng_to_cell(lat, lng, H3_RES)
