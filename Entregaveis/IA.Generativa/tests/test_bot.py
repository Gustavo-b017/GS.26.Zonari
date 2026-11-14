"""Bot: recuperacao por IDF, fontes validas, fora do escopo, janela de historico."""
from tests.conftest import ok
from zonari_ia.bot import Bot, podar
from zonari_ia.recuperacao import carregar_base, deduplicar_frases, recuperar, Trecho


def test_recuperacao_traz_trecho_certo():
    base = carregar_base()
    assert recuperar("o que significa endereco_nao_localizado?", base)[0].id.startswith("04-erros-comuns.md#endereco_nao_localizado")
    assert recuperar("o que é revisão reforçada no cadastro?", base)[0].id == "03-cadastro-comprovante.md#Revisão reforçada"
    assert recuperar("o círculo de proteção mostra minha localização em tempo real?", base)[0].id.startswith("05-circulo-protecao.md")
    assert recuperar("Como confirmo um ponto de atenção?", base)[0].id.startswith("02-relatos-e-confirmacao.md#Como confirmar")
    assert recuperar("Quem vê minha localização ao vivo?", base)[0].id.startswith("08-localizacao-ao-vivo.md")
    assert recuperar("Como excluo minha conta?", base)[0].id == "10-excluir-casa-e-conta.md#Como excluir minha conta"
    assert any(t.id.startswith("07-conta-e-entrada.md") for t in recuperar("Como crio minha conta?", base))


def test_pergunta_sem_relacao_nao_recupera_nada():
    assert recuperar("qual a receita de bolo de cenoura?", carregar_base()) == []


def test_dedup_remove_frase_repetida_entre_trechos():
    a, b = deduplicar_frases([Trecho("a", "Frase unica um. Repetida aqui."), Trecho("b", "Repetida aqui. Outra coisa.")])
    assert "Repetida" in a.texto and "Repetida" not in b.texto and "Outra coisa" in b.texto


def test_resposta_com_fonte_valida(cfg, http):
    chamadas = http(ok({"resposta": "Significa que a rua não está na base.", "fontes": ["04-erros-comuns.md#endereco_nao_localizado"],
                        "confianca": "alta", "fora_do_escopo": False}))
    r, _ = Bot(cfg).perguntar("o que é o erro endereco_nao_localizado?")
    assert r.confianca == "alta" and not r.fora_do_escopo
    assert "[fonte: 04-erros-comuns.md#endereco_nao_localizado]" in chamadas[0]["messages"][-1]["content"]


def test_fonte_inexistente_reparo_e_depois_fallback(cfg, http):
    ruim = {"resposta": "x", "fontes": ["inventado.md#nada"], "confianca": "alta", "fora_do_escopo": False}
    http(ok(ruim), ok(ruim))
    r, m = Bot(cfg).perguntar("o que é o erro endereco_nao_localizado?")
    assert m.reparos == 1 and r.fora_do_escopo and r.confianca == "baixa"


def test_fora_do_escopo_nao_chama_o_modelo(cfg, http):
    chamadas = http()
    r, _ = Bot(cfg).perguntar("qual a receita de bolo de cenoura?")
    assert r.fora_do_escopo and r.fontes == [] and chamadas == []


def test_janela_preserva_system_e_limita_mensagens():
    hist = [{"role": "system", "content": "S"}] + [{"role": "user", "content": str(i)} for i in range(20)]
    p = podar(hist, 6)
    assert p[0]["role"] == "system" and len(p) == 7 and p[-1]["content"] == "19"

