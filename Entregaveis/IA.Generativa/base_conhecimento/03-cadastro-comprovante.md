# Cadastro com comprovante de residência

## Para que serve
No cadastro, o morador envia a foto de uma conta de energia (Enel), água (Sabesp) ou telefonia (Claro). O componente de OCR lê o endereço do titular e o converte em hexágono de casa, que habilita relatos de "morador verificado". O componente de OCR está implementado e testado como API de demonstração; [PLANEJADO] a ligação dele ao app final de cadastro.

## Passo a passo
1. Tire a foto da conta com a página inteira visível, boa luz e sem cortar os cantos.
2. O sistema corrige a perspectiva, reconhece a empresa e extrai o endereço do titular, separando-o de endereços de sede, agência ou central que aparecem na fatura.
3. Você vê o endereço lido e confirma ou corrige. Só depois de confirmar o hexágono é gerado: o OCR sugere, a pessoa decide.

## Revisão reforçada
Quando a confiança da leitura fica abaixo de 0,70, ou algum campo obrigatório (incluindo o bairro) não foi lido, o sistema marca revisão reforçada e mostra um aviso dizendo qual campo conferir. Nesse caso confira cada campo com atenção antes de confirmar.

## Privacidade no cadastro
A foto é lida em memória e descartada; não é gravada em disco nem em log. CPF e nome da fatura não são extraídos. [PLANEJADO] Guardar no perfil só o hexágono e a origem do dado (ocr_confirmado, ocr_corrigido ou manual), nunca a imagem nem o endereço completo.
