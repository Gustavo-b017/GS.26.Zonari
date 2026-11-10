"""Bot de ajuda: recupera trechos -> LLM -> JSON validado (fontes existentes) -> historico com janela deslizante."""
from .config import Config
from .llm import LLMAuthErro, LLMErro, Meta, RegraViolada, SaidaInvalida, gerar_json
from .prompts import carregar
from .recuperacao import Trecho, carregar_base, recuperar
from .schemas import RespostaBot

JANELA = 6  # ultimas 6 mensagens (3 turnos) alem do system
SEM_BASE = RespostaBot(resposta="Não sei responder isso: não encontrei informação sobre esse assunto na base de ajuda do Zonari.",
                       fontes=[], confianca="baixa", fora_do_escopo=True)


def podar(historico: list[dict], n: int = JANELA) -> list[dict]:
    """Janela deslizante que preserva o system (primeira mensagem)."""
    return historico[:1] + historico[1:][-n:]


class Bot:
    def __init__(self, cfg: Config, base: list[Trecho] | None = None):
        self.cfg, self.base = cfg, base or carregar_base()
        self.historico = [{"role": "system", "content": carregar("bot_system")}]
        self.ultima_pergunta = ""

    def _trechos(self, pergunta: str) -> list[Trecho]:
        achados = recuperar(pergunta, self.base)
        if not achados and self.ultima_pergunta and len(pergunta.split()) < 5:  # follow-up curto ("e se der erro?")
            achados = recuperar(f"{self.ultima_pergunta} {pergunta}", self.base)
        return achados

    def perguntar(self, pergunta: str) -> tuple[RespostaBot, Meta]:
        meta = Meta()
        trechos = self._trechos(pergunta)
        if not trechos:  # sem base: nem chama o modelo
            resp = SEM_BASE
        else:
            ids = {t.id for t in trechos}
            ctx = "\n\n".join(f"[fonte: {t.id}]\n{t.texto}" for t in trechos)
            user = {"role": "user", "content": f"TRECHOS\n{ctx}\n\nPERGUNTA\n{pergunta}"}

            def regras(r: RespostaBot) -> None:
                if not r.fora_do_escopo and not r.fontes:
                    raise RegraViolada("resposta sem fontes; cite os ids dos trechos usados ou marque fora_do_escopo=true")
                inexistentes = [f for f in r.fontes if f not in ids]
                if inexistentes:
                    raise RegraViolada(f"fontes inexistentes: {inexistentes}; use apenas {sorted(ids)}")

            try:
                resp = gerar_json(podar(self.historico) + [user], RespostaBot, self.cfg, meta, regras)
            except LLMAuthErro:
                raise
            except (SaidaInvalida, LLMErro):
                resp = RespostaBot(resposta="Não consegui gerar uma resposta confiável agora. Tente de novo em instantes.",
                                   fontes=[], confianca="baixa", fora_do_escopo=True)
        # historico guarda so a pergunta crua e a resposta (trechos sao recuperados de novo a cada turno)
        self.historico += [{"role": "user", "content": pergunta}, {"role": "assistant", "content": resp.model_dump_json()}]
        self.ultima_pergunta = pergunta
        return resp, meta
