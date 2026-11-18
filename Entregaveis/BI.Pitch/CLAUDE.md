# BI.Pitch: negócio e pitch (BI & Startup Development, prof. Henio Scheidt, 14 pts: pitch 7 + MVP 7)

Entrega: vídeo-pitch (até 5 min, demo, o autor fala em todos os blocos) + PDF único com Lean Canvas, modelo de negócio e links clicáveis. Critérios em `docs/oficial/desafio-gs-citizentech.md` (seção 4.3).

## Mapa

- `lean-canvas.md`: 9 blocos (resumo, detalhe, status VALIDADO/SUSTENTADA/PARCIAL/HIPÓTESE, evidência) + "CP1, CP2 e o que mudou pelo caminho". Fonte única do canvas.
- `modelo-de-negocio.md`: segmentos, preços e premissas (P1 a P7), custo mensal R$ 705,76, ponto de equilíbrio. Único dado medido: infra US$ 12,41/mês (`Entregaveis/DevOps`).
- `indicadores.md`: indicadores, fórmula, fonte, baseline (só o que a gold do pipeline de Dados prova), meta, ODS 9 e 11 (meta 11.7).
- `pitch-e-demo.md`: roteiro do pitch em 6 blocos (4:40) e demo de 2 min; falado pelo autor (entrega individual).
- `validacao/`: `personas.md` (3 arquétipos: Ana, Marcos, Célia; respostas às 8 perguntas, jornada, H1 a H8, objeções), `evidencias-publicas.md` (hipótese → fonte, ano, número, link; evidências internas do pipeline; fontes), `roteiro-entrevista.md` (as 8 perguntas) e `resultados.md` (opcional, ficha de entrevista de campo; vazia hoje).
- `CPs/`: material de CP1 e CP2, projeto Yamanashi (pousadas, grupo de 5), SEM relação com o Zonari; anexado só porque o enunciado pede o histórico desde o CP1. `CPs/README.md` declara isso. Só `CP1/01`, `03`, `04` e `CP2/02` são versionados (limpos); o resto tem nomes de terceiros e está no `.gitignore` da raiz.
- `demo/`: foto do comprovante sintético usada na demo do vídeo (`comprovante-sintetico.jpg`), gerada pelo gerador sintético com endereço perto da Paulista (Rua Haddock Lobo, 306); gabarito ao lado em `gabarito.json`.
- `video/link.txt`: URL pública do vídeo (https://youtu.be/8uMhTqJYI-M, "Pitch com Demo"; 525 s, acima do limite de 300 s do enunciado). `Pitch com Demo.mp4` ao lado é o arquivo bruto, não versionado.
- `relatorio/`: `gerar.py` (monta o PDF) e `render.py` (renderizador copiado do DevOps).

## Gerar o PDF

`pip install -r relatorio/requirements.txt` e, em `relatorio/`: `python gerar.py`. Saída: `relatorio/relatorio.pdf`. Ordem: capa com links, canvas (intro, grade, detalhe), modelo, indicadores, validação (personas em cartões, leitura cruzada, tabela de evidências públicas, status das hipóteses, evidências internas, fontes clicáveis), ficha técnica.

O gerador lê: os .md desta pasta; `README.md` raiz (URL do MVP = 1ª URL `azurewebsites.net`; seção "1. Ficha Técnica"); `git remote get-url origin` (repositório); `video/link.txt` (vídeo). Identificação (nome, RM, data) no topo de `gerar.py`.

## O que quebra se mexer errado

- [DECIDIDO 2026-11-17] CP1 e CP2 não têm relação com o Zonari (outro projeto, Yamanashi). Nunca apresentá-los como histórico, evolução ou validação do Zonari em canvas, pitch, PDF ou relatório; só anexo exigido pelo enunciado. Hipóteses do Zonari nasceram e foram testadas só na GS.

- `lean-canvas.md`: a tabela precisa manter as 5 colunas e os nomes dos blocos ("N. Nome"); a grade do PDF usa a coluna Resumo (cabe ~150 caracteres; o gerador avisa no console se estourar) e a 1ª palavra do Status (VALIDADO, SUSTENTADA, PARCIAL ou HIPÓTESE, em maiúsculas; o resto, entre parênteses, vai só para a tabela de detalhe).
- `personas.md`: o gerador lê por rótulo (`**Perfil:**`, `**Rotina e trajetos:**`, `**Hoje usa:**`, `**Frase-síntese:**`, `**Objeção:**`, `**Disposição a pagar:**`), pelas seções `### Respostas` e `### Jornada` e pela `## Leitura cruzada`; cada persona é um `## Nome`. Não renomear. O texto nunca diz que houve entrevista com morador real: persona é arquétipo.
- `evidencias-publicas.md`: a tabela precisa das colunas Hipótese, Evidência, O que sustenta, Status (as linhas H1 a H8 viram a tabela de status); `## Evidências internas (pipeline de Dados)` e `## Fontes` (linhas `- [rótulo](url)`) são lidas por título. Número só com fonte lida; sem número, escrever "sem fonte".
- `resultados.md`: opcional. Com alguma linha `- Perfil ...):` preenchida, o PDF acrescenta "Entrevistas de campo"; vazio, a seção some em silêncio. Não renomear essas linhas.
- Sem `video/link.txt`, o PDF mostra "LINK DO VÍDEO PENDENTE" em vermelho e o console avisa. Remote do git ou README sem URL azurewebsites faz o gerador falhar.
- Números do modelo (R$ 705,76, 736,60, 2 condomínios, 84 assinantes) estão em `modelo-de-negocio.md`, `pitch-e-demo.md` e `lean-canvas.md`; mudou premissa, atualizar os três.

## Falta para o usuário

1. Decidir o que de `CPs/` vai para o repo público (nomes/RMs de colegas) (anexo exigido pelo enunciado, declarado como projeto distinto).
2. [DECIDIDO 2026-11-18] Vídeo de 8:45 (limite do enunciado 5:00) mantido como está; o dono alinha com o professor depois. Se trocar a URL: `video/link.txt` → `gerar.py` → `preparar_entrega.py BI.Pitch`.
3. Criar as contas de demonstração na produção.
4. Confirmar as premissas de preço, câmbio e custo (P1 a P7) ou trocar por números pesquisados.
5. Tornar o repositório público em 19/11 antes do envio e enviar `Pre.Entrega/BI.Pitch/Zonari_BI_Pitch.pdf` no portal (envio individual) até 19/11/2026 23h55.
6. Opcional: entrevistas de campo reais em `validacao/resultados.md`.

## Entrega
- Enviar: `relatorio/relatorio.pdf` (Lean Canvas, modelo de negócio e links de vídeo, MVP e repositório).
- Onde: portal da disciplina (FIAP). Prazo: 19/11/2026 23h55. Mapa de status por pasta e fluxo: README raiz, seção "Gestão de entregas".
- Pacote: `python scripts/preparar_entrega.py BI.Pitch` (na raiz do repo) monta o pacote em `Pre.Entrega/BI.Pitch/` e recusa se faltar artefato. Exige `video/link.txt` com a URL do vídeo.
- Pendências: ver "Falta para o usuário". Pacote já gerado em `Pre.Entrega/BI.Pitch/` (só o PDF).
