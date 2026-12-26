# Exploração dos informes mensais de FII da CVM em 2026

Data da exploração: 26/12/2026.

## Fonte

1. Fonte oficial: Portal Dados Abertos da CVM, informes mensais de fundos de investimento imobiliário.
2. Arquivo explorado: `inf_mensal_fii_2026.zip`.
3. URL: https://dados.cvm.gov.br/dados/FII/DOC/INF_MENSAL/DADOS/inf_mensal_fii_2026.zip
4. Tamanho baixado: 1.542.318 bytes.
5. SHA256 do arquivo baixado: `560ADC15B4AC316057B70EC9200816FB4FFCC244004582E5AD9707FAFD81C91D`.
6. O ZIP fica fora do repositório, em `C:\Users\Rodrigo\Documents\Projetos\radar-invest-dados`.
7. O repositório guarda código, testes e decisões. O dado bruto é insumo externo e pode ser baixado novamente da fonte oficial.
8. Leitura feita direto de dentro do ZIP com pandas, separador `;`, codificação `latin1` e separador decimal `.`.

## Arquivos e tamanho

1. `inf_mensal_fii_geral_2026.csv`: 14.562 linhas e 37 colunas.
2. `inf_mensal_fii_complemento_2026.csv`: 14.562 linhas e 30 colunas.
3. `inf_mensal_fii_ativo_passivo_2026.csv`: 14.562 linhas e 52 colunas.
4. Os três arquivos cobrem janeiro a novembro de 2026.
5. Dezembro de 2026 ainda não aparece porque o informe mensal é entregue depois do fechamento do mês.
6. Os três arquivos têm 1.476 valores distintos em `CNPJ_Fundo_Classe`.

## O que uma linha representa

1. Uma linha não é um fundo.
2. Uma linha representa o registro de um fundo ou de uma classe em um mês de referência.
3. `CNPJ_Fundo_Classe` identifica o fundo ou a classe.
4. `Data_Referencia` indica o mês do informe.
5. `Versao` indica a versão do informe.
6. `Data_Entrega` indica quando a informação foi entregue e importa para não usar informação do futuro em análises históricas.
7. `Nome_Fundo_Classe` é nome de exibição, não código.
8. `Codigo_ISIN` é outro código do ativo, mas não é o ticker negociado na bolsa.
9. `CNPJ_Administrador` identifica a administradora, não o fundo.
10. Só o arquivo geral tem `Tipo_Fundo_Classe`.

## Chave e duplicidades

1. No arquivo geral, a chave candidata é `CNPJ_Fundo_Classe` mais `Data_Referencia` mais `Tipo_Fundo_Classe`.
2. Com essa chave, o arquivo geral tem zero duplicidades.
3. O arquivo geral tem 14.446 linhas do tipo Classe e 116 linhas do tipo Fundo.
4. São 1.459 CNPJ só como Classe, 15 CNPJ só como Fundo e 2 CNPJ nos dois tipos ao longo de 2026.
5. Filtrar somente Classe excluiria os 15 CNPJ que aparecem só como Fundo.
6. O único par repetido por CNPJ e mês no arquivo geral é o CNPJ `56.978.773/0001-00`, em outubro de 2026.
7. Nesse par, as duas linhas têm `Versao` 1, a mesma `Data_Entrega` e o mesmo `Codigo_ISIN`.
8. A única diferença entre as duas linhas é `Tipo_Fundo_Classe`, uma como Fundo e outra como Classe.
9. Portanto, esse par não é uma reapresentação resolvida simplesmente pela maior versão.
10. Complemento e ativo e passivo não têm `Tipo_Fundo_Classe`.
11. Cada um desses dois arquivos tem um par de linhas idênticas em todas as colunas para o mesmo CNPJ e mês.
12. Sem remover essas cópias exatas, a junção do geral com o complemento produz 14.564 linhas, porque 2 linhas do geral combinam com 2 linhas do complemento e geram 4 linhas onde deveriam existir 2.
13. Removendo somente cópias exatas de complemento e ativo e passivo, cada um cai para 14.561 linhas.
14. Depois dessa limpeza, a junção do geral com o complemento volta para 14.562 linhas, sem multiplicação.
15. Fundo e Classe devem ser preservados e identificados pelo tipo. Somar os dois tipos como se fossem fundos diferentes no mesmo mês pode contar o mesmo patrimônio duas vezes.

## Campos escolhidos para a v0.1

Campos de identificação e contexto:

1. `CNPJ_Fundo_Classe`.
2. `Data_Referencia`.
3. `Data_Entrega`.
4. `Versao`.
5. `Tipo_Fundo_Classe`.
6. `Nome_Fundo_Classe`.
7. `Segmento_Atuacao`, com a ressalva de qualidade registrada abaixo.

Campos financeiros iniciais:

1. `Patrimonio_Liquido`, para mostrar o tamanho do patrimônio líquido do fundo ou da classe.
2. `Valor_Patrimonial_Cotas`, para mostrar o valor patrimonial por cota.
3. `Percentual_Dividend_Yield_Mes`, para mostrar o rendimento percentual informado para o mês.

O dividend yield já vem informado pela fonte. O RadarInvest lê, valida e mostra esse valor. Ele não deve ser recalculado nem corrigido por chute.

## Problemas de qualidade encontrados

1. Campo vazio significa não informado nesta exploração. Vazio não deve virar zero.
2. `Mandato` está vazio nas 14.562 linhas do arquivo geral.
3. `CRI`, `LCI` e `Cedulas_Debentures` estão vazios nas 14.562 linhas do ativo e passivo.
4. Coluna totalmente vazia não serve para a v0.1.
5. `Codigo_ISIN` tem 2.214 vazios no arquivo geral.
6. `Patrimonio_Liquido` tem 1 vazio, 84 zeros e 190 negativos. A mediana é de aproximadamente R$ 104,8 milhões.
7. `Valor_Patrimonial_Cotas` tem 1 vazio, 100 zeros, 188 negativos e máximo de aproximadamente R$ 36 milhões por cota.
8. `Percentual_Dividend_Yield_Mes` tem 886 vazios, 7.923 zeros e 763 negativos.
9. A escala principal do dividend yield é fração. A mediana dos valores positivos por mês fica entre 0,007829 e 0,008754, perto de 0,8% ao mês.
10. Existem extremos incompatíveis com essa escala, como -20,743026 para o PENINSULA FII RL em fevereiro de 2026 e 10,19 para o HEDGE FUND ZETA FII em abril de 2026.
11. No caso do HEDGE FUND ZETA FII, patrimônio líquido e valor patrimonial também estão zerados no mesmo registro.
12. Valores extremos devem ser marcados como suspeitos para revisão. Não devem ser divididos por 100 automaticamente nem apresentados como rendimento confiável.
13. O CNPJ `22.044.621/0001-00`, tipo Fundo, em fevereiro de 2026, aparece sem nome, sem patrimônio líquido, sem valor patrimonial e sem dividend yield.
14. `Segmento_Atuacao` é fraco para classificação detalhada. Multicategoria e Outros somam 10.601 das 14.562 linhas.
15. Fonte oficial não significa dado limpo. A ingestão precisa validar chave, duplicidades, vazios, zeros, negativos e extremos antes de mostrar qualquer ranking.

## O que a fonte não entrega

1. Não há ticker negociado na bolsa nesta fonte.
2. Na v0.1, o fundo ou a classe deve ser identificado por nome, CNPJ e tipo.
3. `Codigo_ISIN` pode ser guardado como código complementar, mas tem vazios e não substitui o ticker.
4. Ligar CNPJ ao ticker exigirá outra fonte ou uma tabela de correspondência construída e validada depois.