# ADR 0001: Fonte de dados e formato de ingestão dos FIIs

Status: aceito em 26/12/2026.

## Contexto

1. A v0.1 do RadarInvest cobre somente fundos de investimento imobiliário.
2. O projeto precisa de uma fonte pública, rastreável e reproduzível para identificar fundos ou classes e acompanhar patrimônio líquido, valor patrimonial por cota e dividend yield mensal.
3. A exploração de 26/12/2026 usou o ZIP anual oficial da CVM com informes mensais de FII de 2026.
4. O arquivo explorado contém três CSVs: geral, complemento e ativo e passivo.
5. Cada arquivo tem 14.562 linhas, cobrindo janeiro a novembro de 2026, com 1.476 valores distintos de `CNPJ_Fundo_Classe`.
6. Uma linha representa o registro de um fundo ou de uma classe em um mês de referência. Uma linha não representa um fundo inteiro ao longo do tempo.
7. A fonte não traz ticker negociado na bolsa.
8. A fonte oficial contém vazios, zeros, negativos, extremos e duplicidades que precisam de regra explícita.
9. As evidências completas estão em `docs/exploracao-cvm-2026.md`.

## Decisão

### Fonte e armazenamento do dado bruto

1. A fonte primária da v0.1 será o informe mensal de FII publicado pela CVM em dados abertos.
2. O ZIP anual será baixado da CVM e guardado fora do repositório Git.
3. O repositório guardará código, testes, documentação e decisões. Ele não guardará o dado bruto baixado.
4. Cada ingestão deverá registrar ano, URL de origem, data do download, tamanho do arquivo e SHA256.
5. Os CSVs serão lidos direto de dentro do ZIP, com separador `;`, codificação `latin1` e separador decimal `.`, enquanto esse for o formato publicado.

### Identidade e chave

1. `CNPJ_Fundo_Classe` identifica o fundo ou a classe.
2. `Data_Referencia` identifica o mês do informe.
3. `Tipo_Fundo_Classe` distingue Fundo de Classe e faz parte da chave no arquivo geral.
4. A chave do arquivo geral será `CNPJ_Fundo_Classe` mais `Data_Referencia` mais `Tipo_Fundo_Classe`.
5. Complemento e ativo e passivo serão ligados ao geral por `CNPJ_Fundo_Classe` mais `Data_Referencia`, porque esses arquivos não trazem o tipo.
6. `Versao` e `Data_Entrega` serão preservadas. `Data_Entrega` é necessária para saber quando a informação passou a existir e evitar uso de informação do futuro em análises históricas.
7. Na v0.1, a identificação exibida será nome, CNPJ e tipo. Ticker não será inventado nem inferido a partir do nome.
8. `Codigo_ISIN` poderá ser preservado como código complementar, sabendo que ele tem vazios e não substitui o ticker.

### Duplicidades e reapresentações

1. Linhas idênticas em todas as colunas serão removidas de complemento e ativo e passivo antes de qualquer junção.
2. Essa regra evita multiplicação de linhas. Na exploração, sem essa limpeza, a junção do geral com o complemento gerou 14.564 linhas em vez de 14.562.
3. Fundo e Classe serão preservados. A ingestão não filtrará somente Classe, porque 15 CNPJ aparecem só como Fundo nos dados explorados.
4. Quando o mesmo CNPJ e mês tiver registros Fundo e Classe, os dois serão mantidos com o tipo explícito.
5. Agregações não somarão Fundo e Classe do mesmo CNPJ e mês como se fossem entidades econômicas separadas sem uma regra específica e documentada.
6. Se houver reapresentação verdadeira para a mesma chave completa, a ingestão ficará com a maior `Versao`.
7. Se houver empate de versão com valores diferentes para a mesma chave, o registro será marcado para revisão. A ingestão não escolherá uma linha silenciosamente por ordem de leitura.
8. Toda junção deverá validar a quantidade de linhas antes e depois. A junção não pode aumentar a quantidade de linhas do arquivo geral sem explicação registrada.

### Campos da v0.1

Campos de identificação e contexto:

1. `CNPJ_Fundo_Classe`.
2. `Data_Referencia`.
3. `Data_Entrega`.
4. `Versao`.
5. `Tipo_Fundo_Classe`.
6. `Nome_Fundo_Classe`.
7. `Segmento_Atuacao`, tratado como classificação fraca porque Multicategoria e Outros dominam a base explorada.

Campos financeiros iniciais:

1. `Patrimonio_Liquido`.
2. `Valor_Patrimonial_Cotas`.
3. `Percentual_Dividend_Yield_Mes`.

### Qualidade dos dados

1. Campo vazio significa não informado e permanecerá vazio. Vazio nunca será convertido em zero.
2. Zero informado e valor negativo informado serão preservados na camada bruta e sinalizados na camada de qualidade quando forem suspeitos para exibição ou ranking.
3. `Patrimonio_Liquido` menor ou igual a zero e `Valor_Patrimonial_Cotas` menor ou igual a zero serão marcados para revisão antes de entrar em ranking.
4. `Percentual_Dividend_Yield_Mes` será tratado como fração. Por exemplo, 0,008 representa aproximadamente 0,8% no mês.
5. Dividend yield com valor absoluto acima de 0,05 será marcado como suspeito para revisão. Ele não será dividido por 100 automaticamente e não entrará em ranking confiável sem validação.
6. Registro sem nome e sem patrimônio líquido não será exibido como fundo válido na v0.1, mas permanecerá rastreável no relatório de qualidade.
7. Colunas totalmente vazias não serão usadas na v0.1.
8. A ingestão deverá produzir contagens de vazios, zeros, negativos, extremos e duplicidades removidas, para que a qualidade da fonte seja visível e não escondida.

## Alternativas consideradas

1. Usar site ou API de terceiro como fonte primária. Rejeitada para a v0.1 porque adiciona dependência externa, pode esconder a origem do dado e pode mudar formato ou acesso sem aviso. Pode ser reconsiderada depois para ticker, preço de mercado ou conferência.
2. Raspar páginas de administradoras ou de sites de FIIs. Rejeitada porque é frágil, difícil de reproduzir e pior para auditoria.
3. Guardar os CSVs brutos dentro do repositório Git. Rejeitada porque incha o histórico com insumo externo que pode ser baixado novamente da fonte oficial.
4. Filtrar somente registros do tipo Classe. Rejeitada porque excluiria CNPJ que aparecem só como Fundo.
5. Converter vazio em zero. Rejeitada porque mistura ausência de informação com valor econômico zero e distorce médias, rankings e comparações.
6. Corrigir automaticamente dividend yield extremo dividindo por 100. Rejeitada porque a exploração mostra suspeita de unidade em alguns registros, mas não prova a intenção de cada preenchimento.
7. Usar nome do fundo como chave. Rejeitada porque nome é texto de exibição, pode mudar e pode faltar.

## Consequências

1. O RadarInvest terá uma fonte oficial e reproduzível para a v0.1.
2. A atualização será mensal e atrasada em relação ao mês de referência, porque depende da entrega dos informes.
3. A v0.1 não mostrará ticker nem preço de mercado a partir desta fonte.
4. Ligar CNPJ a ticker exigirá outra fonte ou uma tabela de correspondência validada em decisão futura.
5. A ingestão precisará de uma camada de qualidade desde o início. Mostrar número sem validação fica proibido pelo desenho do projeto.
6. Preservar Fundo e Classe aumenta a fidelidade à fonte, mas exige cuidado permanente em contagens e agregações.
7. O projeto aceita começar com nome, CNPJ e tipo na tela em troca de não inventar correspondência com ticker.
8. Se a CVM mudar layout, codificação, separador ou significado de campo, a ingestão deverá falhar de forma visível e esta decisão deverá ser revisitada.