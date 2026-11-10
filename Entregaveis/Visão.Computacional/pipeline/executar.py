"""Orquestra o pipeline: foto -> perspectiva -> pré-processamento -> OCR -> empresa -> endereço do titular."""
import cv2

from geo.geocodificar import buscar_tabela
from pipeline import classificar, extrair, ocr, perspectiva, preprocessamento as pp
from pipeline.validar import validar


def processar(img_bgr, variante: str = pp.PADRAO, corrigir_perspectiva: bool = True) -> dict:
    """Retorna dict com empresa, endereço sugerido (campos), candidatos, confianças e artefatos (imagem_corrigida,
    linhas_ocr). Nunca decide sozinho: o endereço é SUGESTÃO para o usuário confirmar/corrigir."""
    corrigida, cantos, metodo = perspectiva.corrigir(img_bgr) if corrigir_perspectiva else (img_bgr, None, "desligada")
    cinza, angulo = pp.deskew(pp.para_cinza(corrigida))
    prep = pp.VARIANTES[variante](cinza)
    leitura = ocr.ler(prep)
    cabecalho = ocr.ler(pp.cabecalho_invertido(cinza), psm=6)["texto"]  # só para identificar a empresa
    cls = classificar.classificar(cabecalho + "\n" + leitura["texto"])
    cands = extrair.candidatos(leitura["linhas"], cls["empresa"])
    if not cands or validar(cands[0]["campos"]):  # leitura incompleta: tenta outra segmentação de página (psm 6)
        leitura2 = ocr.ler(prep, psm=6)
        cands2 = extrair.candidatos(leitura2["linhas"], cls["empresa"])
        if cands2 and (not cands or len(validar(cands2[0]["campos"])) < len(validar(cands[0]["campos"]))):
            leitura, cands = leitura2, cands2
    sugerido = cands[0]["campos"] if cands else {}
    return {
        "empresa": cls["empresa"], "tipo_documento": cls["tipo"], "confianca_empresa": cls["confianca"],
        "perspectiva": {"corrigida": cantos is not None, "metodo": metodo,
                        "cantos": None if cantos is None else cantos.round(1).tolist(), "deskew_graus": round(angulo, 2)},
        "endereco_titular": sugerido,
        "confianca_endereco": extrair.confianca(cands),
        "erros_validacao": validar(sugerido) if cands else ["nenhum endereço encontrado"],
        "cep_consistente": bool(cands) and buscar_tabela(
            sugerido["logradouro"], sugerido["cep"], sugerido.get("cidade", ""), sugerido.get("uf", ""))[1] == "cep+logradouro",
        "candidatos": [{"texto": c["texto"], "campos": c["campos"], "score": c["score"], "motivos": c["motivos"]}
                       for c in cands[:5]],
        "conf_ocr_media": round(leitura["conf_media"], 1),
        "texto_bruto": leitura["texto"],
        "imagem_corrigida": corrigida,
        "bbox_endereco": cands[0]["bboxes"] if cands else [],
        "intermediarios": {"preprocessada": prep, "palavras": leitura["palavras"]},  # só para avaliacao/etapas.py
    }


def processar_arquivo(caminho: str) -> dict:
    img = cv2.imread(caminho)
    if img is None:
        raise ValueError(f"não foi possível abrir a imagem: {caminho}")
    return processar(img)
