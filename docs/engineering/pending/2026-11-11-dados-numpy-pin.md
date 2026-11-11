# Pin de numpy do pipeline de dados

Status: aberto · levantado em 2026-11-11

**O que é.**
- `Entregaveis/Dados/requirements.txt:3`: `numpy==2.5.4`.
- Esse pin não instala no venv Python 3.11 local (informado na fatia; exige Python >= 3.12). No container do Airflow vale a constraint da imagem.

**Por que importa.** Quem roda o pipeline fora do container não consegue instalar as dependências com o pin atual.

**Em jogo.** Subir o Python do venv local para 3.12, ou relaxar o pin para uma versão que instale em 3.11 (mudança de dependência, valida com a execução completa).

**Caminho provável.** Decidir a versão de Python do projeto de dados e alinhar o pin a ela.

**Como fechar.** Escolher uma das opções, reinstalar com `pip install -r requirements.txt` no venv escolhido e rodar `python -m pytest` em `Entregaveis/Dados`.

**Dono.** Equipe de dados.
