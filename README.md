# Zonari: cuidar de quem é seu

Zonari é um sistema de segurança comunitária por bairro. Ele cruza boletins de ocorrência da SSP-SP com relatos dos próprios moradores, dentro de uma grade de hexágonos (H3), para mostrar onde a atenção é necessária agora, e não o bairro inteiro.

Este repositório é o MVP individual na GS CitizenTech (FIAP 2026, 4º ano de Engenharia de Software). Um único produto atravessa as sete disciplinas: cada uma entrega um componente que se encaixa no mesmo sistema.

## 1. Ficha Técnica do MVP

| Campo                     | Conteúdo                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| ------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Nome do produto           | Zonari (empresa e produto com a mesma marca)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| Cidadão e território    | Moradores de bairros urbanos que querem saber o nível de atenção do espaço onde moram e circulam (um hexágono de ~170 m e os pontos de atenção dentro dele) e do trajeto de quem amam. O recorte é o espaço onde o problema acontece, nunca um quarteirão ou o bairro inteiro. Públicos planejados, ainda fora do MVP: prefeitura e guarda municipal (painel de hexágonos), condomínios e empresas (plano em grupo). MVP em São Paulo, hexágonos H3 de resolução 9.                                                                                                                                                                            |
| Problema, em uma frase    | O cidadão vê o bairro inteiro como "perigoso" ou "seguro", sem granularidade nem confiança no dado.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| Proposta de valor         | Atenção por hexágono, não por bairro, com confiança comunitária (um relato só conta depois de confirmado por outro morador) e sem expor localização em tempo real.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| Arquitetura: componentes  | Um container no Azure App Service com a API FastAPI (7 contextos DDD) e o front React; banco Postgres no Supabase; OCR de comprovante (Visão) dentro do container; IA Generativa (`zonari_ia`) embutida no container, chamando o LLM no OpenRouter; RPA (UiPath) fora do container; semente de hexágonos gerada pelo pipeline de Dados. Detalhes na seção 3.                                                                                                                                                                                                                                                                                                                                                                                                                 |
| Fontes de dados           | Boletins de ocorrência da SSP-SP (https://www.ssp.sp.gov.br/transparenciassp/; 371.806 BOs na janela de 12 meses até 30/09/2026), pelo pipeline de Dados (a semente do mapa vem da execução real, de 14/11/2026); relatos de moradores (no pipeline atual, dados fictícios); comprovantes sintéticos para testar a Visão.                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| Modelos de IA utilizados  | OCR Tesseract (idioma português) com OpenCV, para ler comprovantes de endereço (Visão). LLM via OpenRouter (padrão `google/gemma-4-31b-it:free`, com fallback para 2 modelos gratuitos), para escrever o aviso de cada hexágono (IA Generativa; no app: resumo no detalhe do hexágono e chat de dúvidas, ambos pelo backend).                                                                                                                                                                                                                                                                                                                                                                                                          |
| URL do MVP e repositório | MVP no ar desde 11/11/2026 (Azure App Service, East US): https://zonari-gs-f4baa2dudmcwenh9.eastus-01.azurewebsites.net. Repositório: https://github.com/Gustavo-b017/GS.26.Zonari                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| Indicadores de impacto    | Hexágonos ativos, relatos confirmados por semana, tempo de confirmação e contratos. Fórmulas, baselines e metas em `Entregaveis/BI.Pitch/indicadores.md`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| ODS conectados            | **ODS 9** (Indústria, inovação e infraestrutura) e **ODS 11** (Cidades e comunidades sustentáveis). Como contribui: **ODS 11, meta 11.7** (espaços públicos seguros e inclusivos): o mapa mostra o nível de atenção por hexágono, para indicar onde a segurança precisa de atenção sem rotular a região inteira. **ODS 9** (infraestrutura urbana): relatos de luz apagada e calçada ruim ficam no mapa como pontos de atenção, depois de confirmados por outro morador. Limites do MVP: os relatos não são encaminhados a órgão de zeladoria, e os BOs da SSP entram pelo pipeline em carga mensal, não ao vivo. |

## 2. Componentes por disciplina

| Disciplina                                  | Componente                                                                                | Pasta                                                                | Estado real                                                                                                                                                                                                                                                                                                                                                            |
| ------------------------------------------- | ----------------------------------------------------------------------------------------- | -------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Big Data Architecture & Data Integration    | Dados: pipeline Airflow (DuckDB, camadas raw até gold)                                   | `Entregaveis/Dados`                                                | A etapa `exportar_app` gera a semente do mapa (`app/backend/seed/hexagonos.csv`), usada pelo backend. Dicionário gold completo. A semente é da execução real com os BOs da SSP (9.297 hexágonos).                                                                                                                                                             |
| Applied Computer Vision                     | Visão: OCR do comprovante de residência                                                 | `Entregaveis/Visão.Computacional`                                 | Importada pelo backend em `app/backend/zonari_api/moradia/infra.py` (rotas `/api/casa/ocr` e `/api/casa/confirmar`) e copiada para a imagem Docker. OCR validado no container (`Entregaveis/Visão.Computacional/evidencias/ocr_container.md`). Limite: geocodifica só 42 logradouros; o resto usa pin manual.                                                |
| Generative AI for Engineering               | IA Generativa: aviso do hexágono e bot de ajuda                                          | `Entregaveis/IA.Generativa`                                        | CLI no terminal e integrada ao app: o backend chama o pacote para o resumo por hexágono e o chat de dúvidas (`app/backend/zonari_api/ia`). Prints 03, 05, 06 e 09 com resposta real; print 04 mostra fallback (evidência do tratamento de falha). Entrega confirmada pelo enunciado do portal: link do repositório (`docs/oficial/genai-enunciado-portal.md`). |
| Robotic Process Automation                  | Automação: robô UiPath de triagem de relatos                                           | `Entregaveis/RPA`                                                  | Robô e portal web local de demonstração. Não conectado à API do app. Falta: prints e vídeo de demonstração.                                                                                                                                                                                                                                                    |
| Secure DevOps Tools & Cloud Computing       | Produção: container, CI/CD e deploy no Azure                                            | `app/Dockerfile`, `.github/workflows/mvp.yml`, `app/DEPLOY.md` | Deploy a cada commit na `main` [DECIDIDO 2026-11-13], atrás do kill switch `ZONARI_DEPLOY_ATIVO`. Limitador de tentativas em memória até haver 2ª instância.                                                                                                                                                                                                  |
| Business Intelligence & Startup Development | Negócio e pitch                                                                          | `Entregaveis/BI.Pitch/`                                            | Lean Canvas, modelo de negócio, indicadores, validação por personas com evidências públicas e PDF gerado e vídeo-pitch (`video/link.txt`) publicado.                                                                                                                                                                                                               |
| Project-Based Maker Lab                     | Físico: totem metálico de ponto de ônibus (SPTrans), com leitura e-ink e solar no topo | `Entregaveis/Maker.Lab/`                                           | CAD, textos, PDF e protótipo virtual prontos. MakerWorld publicado (em verificação em 18/11; confirmar que ficou pública antes do envio). Falta: enviar o pacote.                                                                                                                                                                                                                                                       |

## 3. Arquitetura do MVP

- Um único container (`app/Dockerfile`) roda no Azure App Service. `uvicorn zonari_api.main:app` serve a API em `/api/*` e o build do React em `/`.
- O backend é organizado em DDD, com 7 contextos (identidade, territorio, atencao, moradia, circulo, localizacao, ia). Cada um tem `dominio`, `aplicacao`, `infra` e `api`.
- Dados: Postgres no Supabase, via `DATABASE_URL`. Dev e testes usam SQLite pela mesma variável. Não há migrations: as tabelas são criadas no start.
- Mapa: hexágonos H3 de resolução 9 com score por hexágono. A semente `app/backend/seed/hexagonos.csv` é carregada no start.
- Visão roda dentro do container (Tesseract com idioma português e OpenCV). A IA Generativa também roda no container (`zonari_ia` em `/app/ia`, chamada em processo pelo backend) e só a chamada HTTP ao LLM sai para o OpenRouter. RPA fica fora do container.

```mermaid
flowchart LR
    nav["Navegador (celular)"] -->|HTTPS| front
    subgraph azure ["Azure App Service (1 container)"]
        front["React (build estático)"]
        api["FastAPI /api/*<br/>7 contextos DDD"]
        ocr["Visão<br/>Tesseract + OpenCV"]
        api --> ocr
        ia["IA Generativa<br/>zonari_ia"]
        api --> ia
    end
    ia -->|HTTPS| llm["OpenRouter (LLM)"]
    api -->|DATABASE_URL| pg[("Postgres<br/>Supabase")]
    airflow["Pipeline Airflow<br/>(Dados)"] -->|cópia manual| seed["seed/hexagonos.csv"]
    seed -->|carga no start| api
```

## 4. Como rodar localmente

Pré-requisitos: Python 3.11+ e Node 24.

Setup da primeira vez (uma vez só):

```powershell
cd app/backend
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
cd ../frontend
npm install
cd ../..
```

Depois, na raiz do repo, um comando sobe API e front juntos:

```powershell
node app/dev.mjs
```

Abra `http://localhost:5173` (app) · API em `http://localhost:8000/api/health`. Ctrl+C derruba os dois. O script usa `ZONARI_AMBIENTE=dev` e um `JWT_SECRET` fixo de desenvolvimento (se já houver `JWT_SECRET` no ambiente, ele é respeitado).

- Banco: sem configuração, é SQLite em `app/backend/zonari.db` (para zerar, pare o script e apague o arquivo). Para usar o Supabase, copie `app/backend/.env.example` para `app/backend/.env` e cole a `DATABASE_URL` (Transaction pooler, porta 6543). Atenção: é o **mesmo banco da produção**; dados de teste aparecem no app publicado. Nunca commitar o `.env` (já está no `.gitignore`). O script mostra qual banco usou, sem exibir a URL.
- OCR do comprovante exige o Tesseract instalado localmente. Sem ele, o resto do app funciona normalmente.

Testes e build:

- Backend, em `app/backend`: `.venv\Scripts\python -m pytest -q`
- Frontend, em `app/frontend`: `npm run build`

O OCR de comprovante exige o Tesseract instalado (ver `Entregaveis/Visão.Computacional/README.md`). O resto da API não depende dele.

Detalhes: `app/backend/CLAUDE.md` (configuração, testes, segurança), `app/frontend/CLAUDE.md` (estrutura do front) e `app/CONTRATO.md` (endpoints, regras de score e de pontos).

## 5. Mapa do repositório

| Caminho                         | O que tem                                                                                                                              |
| ------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| `docs/oficial/`               | Enunciado da GS (FIAP) e o PDF original                                                                                                |
| `docs/canvas/`                | Plano do produto (problema, proposta de valor, indicadores, Lean Canvas esboçado) e PoC                                               |
| `docs/reunioes/`              | Registro de reuniões                                                                                                                  |
| `Entregaveis/`                | Um componente por disciplina: `Dados`, `IA.Generativa`, `RPA`, `Visão.Computacional`, `BI.Pitch`, `Maker.Lab`, `DevOps` |
| `Pre.Entrega/`, `Entregue/` | Pacotes de envio: pronto para o dono revisar, e já enviado                                                                            |
| `app/`                        | MVP: `backend/` (FastAPI), `frontend/` (React), `CONTRATO.md`, `Dockerfile`, `DEPLOY.md`                                     |
| `.github/workflows/mvp.yml`   | CI/CD: testes, imagem no GHCR e deploy no Azure                                                                                        |

`Pre.Entrega/` e `Entregue/` guardam só pacotes de envio (ver "Gestão de entregas"). Backend, frontend e cada componente em `Entregaveis/` têm um `CLAUDE.md` com o detalhe técnico. Comece pelo da pasta que você vai mexer.

## Gestão de entregas

Fonte completa de cada disciplina (`Dados`, `Visão.Computacional`, `IA.Generativa`, `RPA`, `Maker.Lab`, `BI.Pitch`, `DevOps`) fica sempre em `Entregaveis/<Disciplina>/` e nunca muda de lugar. Fluxo:

1. Fonte pronta em `Entregaveis/`.
2. `python scripts/preparar_entrega.py <Disciplina>` copia só o que a professora corrige, solto, para `Pre.Entrega/<Disciplina>/` e grava o checklist (onde enviar, prazo 19/11/2026 23h55, links) em `docs/entregas/<Disciplina>.md`; o dono compacta a pasta e envia. Recusa se faltar artefato.
3. O dono revisa `Pre.Entrega/` e envia.
4. Depois de enviar, o dono move a pasta do pacote para `Entregue/<Disciplina>/` (nenhum agente mexe em `Entregue/`).

Nos links entregues aos professores, use a raiz do repositório (o `docs/entregas/<Disciplina>.md` já traz), nunca um caminho de pasta de disciplina.
