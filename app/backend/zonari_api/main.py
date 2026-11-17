"""Composição do app: cria o FastAPI, inclui os routers de cada contexto e serve o build do front."""
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, Response

# Importa os modelos de todos os contextos para o metadata do Base ficar completo.
from zonari_api.atencao import api as atencao_api
from zonari_api.atencao import infra as _atencao_infra  # noqa: F401
from zonari_api.circulo import api as circulo_api
from zonari_api.circulo import infra as _circulo_infra  # noqa: F401
from zonari_api.compartilhado.config import FRONTEND_DIST, PRODUCAO
from zonari_api.compartilhado import observabilidade
from zonari_api.compartilhado.db import Base, SessaoLocal, engine
from zonari_api.ia import api as ia_api
from zonari_api.ia import infra as _ia_infra  # noqa: F401
from zonari_api.identidade import api as identidade_api
from zonari_api.identidade import infra as _identidade_infra  # noqa: F401
from zonari_api.localizacao import api as localizacao_api
from zonari_api.localizacao import infra as _localizacao_infra  # noqa: F401
from zonari_api.moradia import api as moradia_api
from zonari_api.moradia import infra as _moradia_infra  # noqa: F401
from zonari_api.territorio import aplicacao as territorio_app
from zonari_api.territorio import api as territorio_api
from zonari_api.territorio import infra as _territorio_infra  # noqa: F401

SEED_PADRAO = Path(__file__).resolve().parents[1] / "seed" / "hexagonos.csv"


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    Base.metadata.create_all(engine)
    with SessaoLocal() as db:
        territorio_app.carregar_semente(db, Path(os.getenv("SEED_HEXAGONOS", SEED_PADRAO)))
    yield


observabilidade.ativar()
_docs = {"docs_url": None, "redoc_url": None, "openapi_url": None} if PRODUCAO else {}
app = FastAPI(title="Zonari API", version="0.1.0", lifespan=lifespan, **_docs)

for _api in (identidade_api, territorio_api, atencao_api, moradia_api, circulo_api, localizacao_api, ia_api):
    app.include_router(_api.router)

LIMITE_CORPO = 11 * 1024 * 1024
_CSP = (
    "script-src 'self'; style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data: blob: https://*.basemaps.cartocdn.com https://*.cartocdn.com https://server.arcgisonline.com; "
    "connect-src 'self' https://*.basemaps.cartocdn.com https://*.cartocdn.com https://server.arcgisonline.com; "
    "worker-src 'self' blob:; default-src 'self'; frame-ancestors 'none'; base-uri 'self'; "
    "form-action 'self'; font-src 'self' data:"
)
_HEADERS_SEGURANCA = {
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "same-origin",
    "Permissions-Policy": "geolocation=(self), camera=(self)",
    "Content-Security-Policy": _CSP,
}
# Protótipo virtual da maquete: página pública não listada (app/frontend/public/v/<slug>/), HTML único com script inline e GLB em data URI.
_SLUG_MAQUETE = "/v/maquete-6ebb00a0"
_CSP_MAQUETE = (
    "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data: blob:; "
    "connect-src data: blob:; worker-src blob:; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
)


@app.middleware("http")
async def _limite_corpo_e_headers(request: Request, call_next):
    # Recusa antes de ler o corpo: só olha o cabeçalho Content-Length.
    tamanho = request.headers.get("content-length")
    if tamanho is not None and (not tamanho.isdigit() or int(tamanho) > LIMITE_CORPO):
        resposta: Response = JSONResponse(status_code=413, content={"detail": "Corpo da requisição grande demais."})
    elif tamanho is None and request.method in ("POST", "PUT", "PATCH"):
        resposta = JSONResponse(status_code=411, content={"detail": "Envie o tamanho do corpo (Content-Length)."})
    else:
        resposta = await call_next(request)
    resposta.headers.update(_HEADERS_SEGURANCA)
    if request.url.path.startswith(_SLUG_MAQUETE):
        resposta.headers["Content-Security-Policy"] = _CSP_MAQUETE
        resposta.headers["X-Robots-Tag"] = "noindex, nofollow"
    return resposta


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.exception_handler(RequestValidationError)
async def _erro_validacao(request: Request, exc: RequestValidationError) -> JSONResponse:
    erro = exc.errors()[0]
    if erro["type"] == "missing":
        msg = f"Campo obrigatório: {erro['loc'][-1]}."
    else:
        msg = str(erro["msg"]).removeprefix("Value error, ")
    return JSONResponse(status_code=422, content={"detail": msg})


if FRONTEND_DIST.is_dir():
    _raiz = FRONTEND_DIST.resolve()

    @app.get("/{caminho:path}", include_in_schema=False)
    def spa(caminho: str) -> FileResponse:
        if caminho.split("/")[0] == "api":
            raise HTTPException(404, "Rota não encontrada.")
        arquivo = (_raiz / caminho).resolve()
        if arquivo.is_dir():
            arquivo = arquivo / "index.html"
        if arquivo.is_file() and arquivo.is_relative_to(_raiz):
            return FileResponse(arquivo)
        return FileResponse(_raiz / "index.html")
