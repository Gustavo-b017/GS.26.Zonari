# Dimensões: placa de ponto de ônibus SPTrans, poste e altura de informação

Consulta: 2026-11-11. Legenda de confiança: alta = fonte oficial/norma com valor literal; média = fonte secundária ou valor de catálogo de terceiros; baixa = estimativa. Valores marcados ESTIMATIVA não são dados de fonte.

## 1. Placa de parada SPTrans

- **Dimensões (largura, altura, espessura): NÃO ENCONTRADO.** Nenhuma fonte pública indexada trouxe medidas da placa.
- **Manual de identidade visual / comunicação visual:** existe o "Manual de Identidade Visual – Comunicação Visual Interna" (código DV.02.001.2/4, 2021). O documento é marcado como confidencial, com reprodução proibida sem autorização por escrito. Fonte: https://www.sptrans.com.br/media/13911/dv-02-001-2-4-r5-distribuição-interna_parte-2.pdf (só a capa foi indexada; sem medidas). Confiança: alta quanto à existência; medidas NÃO ENCONTRADO.
- **Manual de identidade dos ônibus (2019/2023) e padrão de cor (dez/2025, vermelho trocado por verde):** tratam de veículos, não de placas de parada. Fontes: https://diariodotransporte.com.br/2025/12/18/sptrans-adota-novo-padrao-visual-troca-vermelho-por-verde-e-reforca-imagem-dos-onibus-eletricos/ e https://diariodotransporte.com.br/2019/11/19/sptrans-atualiza-manual-de-identidade-dos-onibus-da-capital-ja-com-as-novas-pinturas/
- **Totem de ponto:** decreto municipal define o totem como elemento de identificação do ponto quando não há abrigo. Não foi localizado o número do decreto nem medidas. Confiança: média (fonte secundária, sem link verificado): NÃO ENCONTRADO para medidas.
- **Fixação da placa (abraçadeira, fita ou parafuso): NÃO ENCONTRADO.**
- **Altura de instalação da placa: NÃO ENCONTRADO.**

Ação recomendada: medir em campo (2–3 paradas de bairro) e fotografar com régua. Isso já é parte da etapa "medir" da disciplina e substitui a fonte que não existe publicamente.

## 2. Poste (concreto, SP)

- **Norma:** NBR 8451 (postes de concreto armado, seção circular ou duplo T, para redes aéreas de distribuição). Fonte de escopo: https://portal.celesc.com.br/arquivos/normas-tecnicas/especificacao-tecnica/E3130010.pdf (define comprimento nominal L como distância topo–base e engastamento e = 0,1 L + 0,6 m). Confiança: alta para a definição de L e de e.
- **Tabela de diâmetros (topo e base) por comprimento: NÃO ENCONTRADO no texto indexado.** A tabela está no Anexo I da DIS-ETE-013 (Neoenergia): https://www.neoenergia.com/documents/d/pernambuco/dis-ete-013-rev-04-pdf (anexo não extraído). Também em NTE 8.280 (Enel, duplo T): https://www.enel.com.br/content/dam/enel-br/one-hub-brasil---2018/sp/padroes-normas-tecnicas-espec/NTE-8.280%20-%20POSTE%20DUPLO%20T%20v3.pdf. O PDF da Enel PM-BR 314.02.2 (circular) foi baixado mas não pôde ser lido (PDF comprimido, sem texto extraível): https://www.eneldistribuicao.com.br/ce/documentos/PM-BR 314.02.2 - Poste de Concreto Circular_VF.pdf
- **Diâmetro na altura de 2–3 m:** NÃO ENCONTRADO. ESTIMATIVA (confiança baixa): poste circular cônico de concreto com diâmetro de ~150–190 mm na altura de 2 m e ~220–260 mm na base. Usar só para desenho preliminar; substituir pela medição real ou pelo Anexo I.
- **Poste de bairro de SP:** pode ser de concreto (circular ou duplo T), metálico ou de madeira, dependendo da concessionária (Enel, Light, Neoenergia não atendem SP da mesma forma). NÃO ENCONTRADO um levantamento de tipos em SP. Medir o diâmetro real em campo é obrigatório antes de projetar a abraçadeira.

## 3. Altura de sinalização / informação ao usuário (NBR 9050)

- **Edição vigente:** ABNT NBR 9050:2015 + Emenda 1 (2020), equivalente à NBR 9050:2020. Fonte: https://canoas.rs.gov.br/norma-abnt-nbr-9050-2015-emenda-1-2020 . Numeração de itens muda entre edições (ângulo de alcance visual aparece como 4.7.1 numa e 4.8.1 em outra). Confiança: alta para a edição; média para a numeração.
- **Faixa de alcance visual com valores (ex.: 1,50 m e 1,60 m): NÃO ENCONTRADO.** As buscas só trouxeram títulos de seção. Os valores de alcance frontal (1,35 m) e lateral (1,20 m) citados por um site técnico são de alcance MANUAL, não visual, e não devem ser usados para painel.
- **Sinalização visual/tátil:** a norma exige sinalização visual, tátil e/ou sonora conforme a aplicação (tabela de aplicação, citada pela Prefeitura de BH, PDF: https://prefeitura.pbh.gov.br/sites/default/files/estrutura-de-governo/obras-e-infraestrutura/pp-sd-cap26-cmv-26.03.10.pdf). Confiança: média.
- **Altura livre mínima de 2,10 m (item citado pela IA na busca, não confirmado):** NÃO CONFIRMADO. Não usar sem verificar o texto da NBR 9050:2020.
- **ESTIMATIVA para o projeto (confiança baixa):** centro do display entre 1,20 m e 1,50 m do piso, para leitura por adulto em pé e cadeirante. Isso é decisão de projeto e deve ser validada com a NBR vigente.
- **Requisito do dono (já decidido):** módulo acima de 2,2 m, antivandalismo. Esse valor é especificação do projeto, não dado de norma, e fica registrado como tal.

## Tabela "parâmetros para o CAD"

| nome_param | valor (mm) | fonte | confiança |
|---|---|---|---|
| placa_SPTrans_largura | NÃO ENCONTRADO (medir em campo) | manual DV.02.001 confidencial, sem medida pública | baixa |
| placa_SPTrans_altura | NÃO ENCONTRADO (medir em campo) | idem | baixa |
| placa_SPTrans_espessura | NÃO ENCONTRADO (medir em campo) | idem | baixa |
| placa_SPTrans_altura_instalacao | NÃO ENCONTRADO (medir em campo) | idem | baixa |
| poste_diametro_altura_2m | ESTIMATIVA 170 (faixa 150–190) | estimativa; tabela NBR 8451 / Anexo I DIS-ETE-013 não extraída | baixa |
| poste_diametro_base | ESTIMATIVA 240 (faixa 220–260) | estimativa | baixa |
| poste_comprimento_nominal_L | NÃO ENCONTRADO (medir / Anexo I) | NBR 8451 via Celesc E-313.0010 (definição) | baixa |
| poste_engastamento_e | 0,1·L + 600 | Celesc E-313.0010 (fórmula) | alta |
| altura_display_centro | ESTIMATIVA 1350 (faixa 1200–1500) | estimativa de projeto; NBR 9050 valor não confirmado | baixa |
| altura_modulo_base_minima | 2200 | requisito do projeto (decidido pelo dono) | alta (decisão) |
| alcance_visual_faixa_valor | NÃO ENCONTRADO | NBR 9050:2020 (verificar item) | baixa |
| inclinacao_painel_graus | 23 | latitude de SP (premissa do projeto) | alta |
