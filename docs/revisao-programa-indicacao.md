# Programa "Indique e Ganhe": o que foi entendido e o que precisa ser decidido

Documento para as donas da E&E Contabilidade revisarem. Os textos do site são **rascunho**:
nada disto é parecer jurídico e nada vai ao ar antes da revisão.

## 1. Como o programa vai funcionar

1. Uma pessoa (o **indicador**) abre a página **Indique e Ganhe** no site.
2. Ela informa os próprios dados (nome, WhatsApp e, se quiser, a chave Pix) e os de quem está
   indicando (nome, telefone e, se souber, o serviço de que a pessoa precisa).
3. A indicação aparece no **painel interno**, na etapa **"A contatar"**, para a Eliete e as
   funcionárias (um login só).
4. A equipe liga para a pessoa indicada, apresenta os serviços e vai registrando no painel:
   reunião marcada, em negociação, fechou, não fechou.
5. Quando a pessoa indicada fecha e **paga o primeiro honorário**, o painel marca a recompensa
   como "a pagar". A equipe confirma a chave Pix com o indicador e paga.
6. Quem indicou fica salvo no painel desde o primeiro envio, com todas as indicações dele.

Recompensa prevista: **valor integral do primeiro honorário** pago pela pessoa indicada.

## 2. Decisões que só as donas podem tomar

Os pontos sem resposta aparecem como `TODO` na página. Marque a resposta ao lado.

| # | Decisão | Resposta |
|---|---|---|
| 1 | Por quanto tempo a indicação vale? (ex.: 90 dias para a pessoa indicada fechar) | **90 dias** (provisório, a confirmar) |
| 2 | Em quantos dias após receber o honorário a recompensa é paga? | **Sem prazo fixo** (provisório; vale confirmar com o jurídico) |
| 3 | Existe valor máximo de recompensa por indicação? | **Sem limite** (provisório, a confirmar) |
| 4 | "Primeiro honorário" é só a primeira mensalidade ou inclui taxa de abertura e outros serviços? | |
| 5 | Clientes atuais podem indicar? Funcionários e parentes de funcionários? | |
| 6 | Quanto tempo guardamos os dados de indicações que não fecharam? (sugestão: 12 meses) | |
| 7 | Quem responde aos pedidos de privacidade (encarregado) e por qual e-mail? | |
| 8 | Razão social, CNPJ e endereço que devem aparecer na política de privacidade. | |
| 9 | Como a recompensa é tratada nos impostos e que comprovante se emite ou se pede? | Retirado da página pública por ora; a dúvida continua valendo para o contador |
| 10 | Se a mesma pessoa for indicada por dois indicadores, vale o primeiro a registrar. De acordo? | |

## 3. Perguntas para o advogado e para o contador

- Pagar recompensa por indicação de clientes é permitido para um escritório de contabilidade?
  Existe regra do CRC-MG ou do CFC sobre isso que precise ser respeitada na divulgação?
- O texto das regras e dos termos de uso está adequado? (A cláusula sobre alterar ou encerrar o
  programa precisa de atenção especial.)
- Qual é a base legal correta (LGPD) para guardar os dados do **indicado**, que não preencheu nada?
- Como tributar e registrar a recompensa paga a uma pessoa física?

## 4. Como o desenho protege vocês

| Risco | O que foi feito |
|---|---|
| Tratar dados de quem não autorizou | O indicador marca que a pessoa indicada **sabe e concorda**. A primeira ligação apresenta quem somos e oferece parar o contato. |
| Coletar mais do que precisa | A chave Pix é **opcional** no envio e é confirmada antes de qualquer pagamento. O campo de observação avisa para não escrever dados sensíveis. |
| Provar o consentimento | O banco guarda quando o indicador aceitou e **qual versão das regras**. |
| Vazamento de dados | O site só consegue **enviar** indicações; nunca ler. Só a equipe logada vê os dados. Cadastro público de usuários desligado. |
| Desvio de recompensa | Um novo envio com o mesmo telefone **não troca o nome nem o Pix** de quem já existe. Pix confirmado por contato direto antes de pagar. |
| Spam e abuso | Campo-isca contra robôs, limite de envios por hora e por pessoa, bloqueio de indicar a si mesmo. |
| Indicação repetida | O banco já marca quando o telefone tinha indicação aberta; o aviso no painel entra na próxima etapa. Vale a primeira. |
| Guardar dados para sempre | Existe uma rotina para apagar indicações "não fechou" antigas e quem ficou sem indicações. |
| Pedidos dos titulares (LGPD) | A pessoa pode pedir acesso, correção ou exclusão. O botão de apagar um cadastro no painel entra na próxima etapa. |
| Disputa sobre as regras | A página das regras é versionada: vale a versão da data da indicação. As regras dizem que não há vínculo de trabalho ou parceria. |

## 5. Primeiro contato com a pessoa indicada

Sugestão de abertura, para a equipe usar:

> "Olá, [nome]! Aqui é da E&E Contabilidade. [Nome de quem indicou] passou seu contato porque você
> pode precisar de apoio com [serviço]. Posso te explicar rapidinho como trabalhamos? Se preferir
> que eu não entre mais em contato, é só me avisar que apagamos seus dados."

## 6. Onde está cada texto

- Regras e página pública: `ferramentas/regras_indicacao.py` (gera `indique-e-ganhe.html`)
- Política de Privacidade e Termos: `ferramentas/gerar_paginas.py`
- Banco e regras de acesso: `supabase/schema.sql`
