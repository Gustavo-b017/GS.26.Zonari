# BI.Pitch: negócio e pitch (BI & Startup Development, prof. Henio Scheidt, 14 pts: pitch 7 + MVP 7)

Entrega: vídeo-pitch (até 5 min, demo, todos falam) + PDF único com Lean Canvas, modelo de negócio e links clicáveis. Critérios em `docs/oficial/desafio-gs-citizentech.md` (seção 4.3).

## Mapa

- `lean-canvas.md`: 9 blocos (resumo, detalhe, status VALIDADO/PARCIAL/HIPÓTESE, evidência) + "o que mudou pelo caminho". Fonte única do canvas.
- `modelo-de-negocio.md`: segmentos, preços e premissas (P1 a P7), custo mensal R$ 705,76, ponto de equilíbrio. Único dado medido: infra US$ 12,41/mês (`Entregaveis/DevOps`).
- `indicadores.md`: indicadores, fórmula, fonte, baseline (só o que a gold do pipeline de Dados prova), meta, ODS 9 e 11 (meta 11.7).
- `pitch-e-demo.md`: roteiro do pitch em 6 blocos (4:40) e demo de 2 min; quem fala por bloco ainda a definir.
- `validacao/`: `roteiro-entrevista.md` (8 perguntas ligadas às hipóteses H1 a H8) e `resultados.md` (ficha com campos vazios).
- `video/link.txt`: URL pública do vídeo (não existe ainda).
- `relatorio/`: `gerar.py` (monta o PDF) e `render.py` (renderizador copiado do DevOps).

## Gerar o PDF

`pip install -r relatorio/requirements.txt` e, em `relatorio/`: `python gerar.py`. Saída: `relatorio/relatorio.pdf`. Ordem: capa com links, canvas (intro, grade, detalhe), modelo, indicadores, validação, ficha técnica.

O gerador lê: os .md desta pasta; `README.md` raiz (URL do MVP = 1ª URL `azurewebsites.net`; seção "1. Ficha Técnica"); `git remote get-url origin` (repositório); `video/link.txt` (vídeo). Identificação (nome, RM, data) no topo de `gerar.py`.

## O que quebra se mexer errado

- `lean-canvas.md`: a tabela precisa manter as 5 colunas e os nomes dos blocos ("N. Nome"); a grade do PDF usa a coluna Resumo (cabe ~150 caracteres; o gerador avisa no console se estourar) e Status (VALIDADO, PARCIAL ou HIPÓTESE, em maiúsculas).
- `resultados.md`: o PDF só mostra os resultados quando alguma linha `- Perfil ...):` tiver texto; senão imprime "PENDENTE: entrevistas a realizar". Não renomear essas linhas.
- Sem `video/link.txt`, o PDF mostra "LINK DO VÍDEO PENDENTE" em vermelho e o console avisa. Remote do git ou README sem URL azurewebsites faz o gerador falhar.
- Números do modelo (R$ 705,76, 736,60, 2 condomínios, 84 assinantes) estão em `modelo-de-negocio.md`, `pitch-e-demo.md` e `lean-canvas.md`; mudou premissa, atualizar os três.

## Falta para o usuário

1. Rodar 2 a 3 entrevistas (`validacao/roteiro-entrevista.md`) e preencher `validacao/resultados.md`; depois atualizar status e hipóteses do canvas.
2. Informar hipóteses validadas nos CP1 e CP2 e o que mudou (bloco "O que mudou pelo caminho").
3. Definir quem fala em cada bloco (todos os integrantes devem aparecer), ensaiar, gravar, publicar com acesso público e gravar a URL em `video/link.txt`.
4. Criar as contas de demonstração na produção.
5. Confirmar as premissas de preço, câmbio e custo (P1 a P7) ou trocar por números pesquisados.
6. Regerar o PDF e enviar no portal (um integrante) até 19/11/2026 23h55.
