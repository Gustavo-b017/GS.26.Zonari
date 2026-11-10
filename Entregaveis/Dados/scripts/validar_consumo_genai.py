"""Valida o consumo pela IA Generativa: lê cada JSON exportado com o mesmo caminho do `aviso --arquivo`
(pydantic, anonimização, regras de moderação e montagem do prompt), sem chamar o LLM.
Uso (venv da GenAI): ../IA.Generativa/.venv/Scripts/python -I -B -X utf8 scripts/validar_consumo_genai.py [pasta-GenAI] [pasta-json]
Padrões: pasta-GenAI = ../IA.Generativa; pasta-json = data/exportacao/genai (relativos à pasta Dados)."""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent  # pasta Dados
ia = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ.parent / "IA.Generativa"
pasta = Path(sys.argv[2]) if len(sys.argv) > 2 else RAIZ / "data" / "exportacao" / "genai"
sys.path.insert(0, str(ia))
from zonari_ia.anonimizar import anonimizar_relatos  # noqa: E402
from zonari_ia.prompts import mensagens_aviso  # noqa: E402
from zonari_ia.regras import aviso_fallback, sinais_de_moderacao  # noqa: E402
from zonari_ia.schemas import Hexagono  # noqa: E402

ok = 0
arquivos = sorted(pasta.glob("hexagono_*.json"))
for a in arquivos:
    try:
        h = Hexagono.model_validate_json(a.read_text(encoding="utf-8"))  # leitura + validação pydantic (como o aviso --arquivo)
        relatos, contagem = anonimizar_relatos(h.relatos)  # anonimização antes de qualquer envio
        sinais = sinais_de_moderacao(h, contagem)  # regras determinísticas de moderação
        msgs = mensagens_aviso(h, relatos)  # prompt montado, não enviado
        aviso_fallback(h, "consumo")  # o contrato de saída (AvisoHexagono) aceita um aviso deste hexágono
        print(f"OK   {a.name}  h3={h.h3_index} bos_30d={h.bos.total_30d} relatos={len(h.relatos)} volume={h.volume} "
              f"pii_removida={json.dumps(contagem)} sinais_moderacao={len(sinais)} mensagens_prompt={len(msgs)}")
        ok += 1
    except Exception as e:  # noqa: BLE001
        print(f"ERRO {a.name}: {type(e).__name__}: {str(e)[:300]}")
print(f"\nresultado: {ok}/{len(arquivos)} arquivos válidos; nenhuma chamada ao LLM")
sys.exit(0 if ok == len(arquivos) and arquivos else 1)
