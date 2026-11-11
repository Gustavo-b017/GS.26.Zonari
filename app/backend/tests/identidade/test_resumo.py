from zonari_api.atencao.infra import Ponto
from zonari_api.compartilhado import limite

SENHA = "senha-forte-1"


def cadastrar(client, email):
    r = client.post("/api/auth/registrar", json={"nome": "Ana", "email": email, "senha": SENHA}).json()
    return r["token"], r["usuario"]["id"]


def cab(token):
    return {"Authorization": f"Bearer {token}"}


def criar(client, token, tipo):
    return client.post(
        "/api/pontos", json={"tipo": tipo, "lat": -23.5505, "lng": -46.6333}, headers=cab(token)
    ).json()["id"]


def resumo(client, token):
    return client.get("/api/me/resumo", headers=cab(token)).json()


def test_resumo_exige_token(client):
    assert client.get("/api/me/resumo").status_code == 401


def test_resumo_conta_so_o_proprio_usuario_e_ignora_ocultos(client, banco):
    limite.limpar()
    token_a, _ = cadastrar(client, "a@exemplo.com")
    token_b, _ = cadastrar(client, "b@exemplo.com")

    p_luz = criar(client, token_a, "luz_apagada")
    p_rua = criar(client, token_a, "rua_deserta")  # tipo diferente: não agrupa com o anterior
    p_b = criar(client, token_b, "outro")
    client.post(f"/api/pontos/{p_luz}/confirmar", headers=cab(token_b))  # B confirma relato de A
    client.post(f"/api/pontos/{p_b}/confirmar", headers=cab(token_a))  # A confirma relato de B

    # círculo: A convida, B entra (vínculo mútuo)
    codigo = client.post("/api/circulo/convite", headers=cab(token_a)).json()["codigo"]
    assert client.post("/api/circulo/entrar", json={"codigo": codigo}, headers=cab(token_b)).status_code == 200

    assert resumo(client, token_a) == {"relatos": 2, "confirmacoes": 1, "membros_circulo": 1}
    assert resumo(client, token_b) == {"relatos": 1, "confirmacoes": 1, "membros_circulo": 1}

    s = banco()
    s.get(Ponto, p_rua).oculto = True  # relato de A oculto
    s.get(Ponto, p_b).oculto = True  # relato de B oculto: a confirmação de A nele some
    s.commit()
    s.close()

    assert resumo(client, token_a) == {"relatos": 1, "confirmacoes": 0, "membros_circulo": 1}
    assert resumo(client, token_b) == {"relatos": 0, "confirmacoes": 1, "membros_circulo": 1}
