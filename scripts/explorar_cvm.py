from pathlib import Path
from zipfile import ZipFile

import pandas as pd

zip_path = Path("../radar-invest-dados/inf_mensal_fii_2026.zip")
chave = ["CNPJ_Fundo_Classe", "Data_Referencia", "Tipo_Fundo_Classe"]


def ler_csv(nome_arquivo: str) -> pd.DataFrame:
    with (
        ZipFile(zip_path) as arquivo_zip,
        arquivo_zip.open(nome_arquivo) as arquivo_csv,
    ):
        return pd.read_csv(
            arquivo_csv,
            sep=";",
            encoding="latin1",
            decimal=".",
        )


arquivos = [
    "inf_mensal_fii_geral_2026.csv",
    "inf_mensal_fii_complemento_2026.csv",
    "inf_mensal_fii_ativo_passivo_2026.csv",
]

for nome_arquivo in arquivos:
    tabela = ler_csv(nome_arquivo)
    print()
    print(nome_arquivo)
    print("shape", tabela.shape)
    print("colunas", list(tabela.columns))
    print("meses", tabela["Data_Referencia"].min(), tabela["Data_Referencia"].max())
    print("cnpj distintos", tabela["CNPJ_Fundo_Classe"].nunique())

    if "Tipo_Fundo_Classe" in tabela.columns:
        print(tabela["Tipo_Fundo_Classe"].value_counts(dropna=False))
    else:
        print("sem coluna Tipo_Fundo_Classe")

    chave_disponivel = [coluna for coluna in chave if coluna in tabela.columns]
    print("chave usada", chave_disponivel)
    print(
        "linhas duplicadas na chave",
        tabela.duplicated(subset=chave_disponivel, keep=False).sum(),
    )
    print("tipos de dados")
    print(tabela.dtypes.value_counts())
    print("colunas com mais vazios")
    print(tabela.isna().sum().sort_values(ascending=False).head(8))

    geral = ler_csv("inf_mensal_fii_geral_2026.csv")
complemento = ler_csv("inf_mensal_fii_complemento_2026.csv")
ativo_passivo = ler_csv("inf_mensal_fii_ativo_passivo_2026.csv")

chave_juncao = ["CNPJ_Fundo_Classe", "Data_Referencia"]

for nome_tabela, tabela in [
    ("complemento", complemento),
    ("ativo_passivo", ativo_passivo),
]:
    duplicadas = tabela[tabela.duplicated(subset=chave_juncao, keep=False)]
    primeira = duplicadas.iloc[0]
    segunda = duplicadas.iloc[1]
    colunas_diferentes = [
        coluna
        for coluna in tabela.columns
        if str(primeira[coluna]) != str(segunda[coluna])
    ]
    print(nome_tabela, "colunas diferentes no par duplicado", colunas_diferentes)
    for coluna in colunas_diferentes:
        print(coluna, primeira[coluna], segunda[coluna])

juntado = geral.merge(
    complemento,
    on=chave_juncao,
    how="inner",
    suffixes=("_geral", "_complemento"),
)
print("geral", geral.shape)
print("complemento", complemento.shape)
print("juntado", juntado.shape)
complemento_limpo = complemento.drop_duplicates()
ativo_passivo_limpo = ativo_passivo.drop_duplicates()
print("complemento limpo", complemento_limpo.shape)
print("ativo passivo limpo", ativo_passivo_limpo.shape)

juntado_limpo = geral.merge(
    complemento_limpo,
    on=chave_juncao,
    how="inner",
    suffixes=("_geral", "_complemento"),
)
print("juntado limpo", juntado_limpo.shape)

print("cnpj distintos por tipo")
print(geral.groupby("Tipo_Fundo_Classe")["CNPJ_Fundo_Classe"].nunique())

cnpj_classe = set(
    geral.loc[geral["Tipo_Fundo_Classe"] == "Classe", "CNPJ_Fundo_Classe"]
)
cnpj_fundo = set(geral.loc[geral["Tipo_Fundo_Classe"] == "Fundo", "CNPJ_Fundo_Classe"])
print("cnpj só Classe", len(cnpj_classe - cnpj_fundo))
print("cnpj só Fundo", len(cnpj_fundo - cnpj_classe))
print("cnpj nos dois tipos", len(cnpj_classe & cnpj_fundo))

campos_v01 = [
    "Patrimonio_Liquido",
    "Valor_Patrimonial_Cotas",
    "Percentual_Dividend_Yield_Mes",
]

print("vazios nos campos da v0.1")
print(complemento_limpo[campos_v01].isna().sum())
print("zeros nos campos da v0.1")
print((complemento_limpo[campos_v01] == 0).sum())
print("negativos nos campos da v0.1")
print((complemento_limpo[campos_v01] < 0).sum())
print(complemento_limpo[campos_v01].describe().T)

print("segmentos")
print(geral["Segmento_Atuacao"].value_counts(dropna=False).head(10))
print("nomes vazios", geral["Nome_Fundo_Classe"].isna().sum())
colunas_extremos = [
    "CNPJ_Fundo_Classe",
    "Data_Referencia",
    "Tipo_Fundo_Classe",
    "Nome_Fundo_Classe",
    "Patrimonio_Liquido",
    "Valor_Patrimonial_Cotas",
    "Percentual_Dividend_Yield_Mes",
]

ordenado_dy = juntado_limpo.sort_values("Percentual_Dividend_Yield_Mes")
print("menores dividend yield")
print(ordenado_dy[colunas_extremos].head(5).to_string(index=False))
print("maiores dividend yield")
print(ordenado_dy[colunas_extremos].tail(5).to_string(index=False))

dy = complemento_limpo["Percentual_Dividend_Yield_Mes"]
print("dy acima de 0,05", (dy > 0.05).sum())
print("dy acima de 1", (dy > 1).sum())
print("dy abaixo de menos 0,05", (dy < -0.05).sum())
print("dy percentis")
print(dy.quantile([0.01, 0.05, 0.95, 0.99, 0.999]))

print("linha sem nome ou sem patrimonio")
sem_nome_ou_pl = juntado_limpo[
    juntado_limpo["Nome_Fundo_Classe"].isna()
    | juntado_limpo["Patrimonio_Liquido"].isna()
]
print(sem_nome_ou_pl[colunas_extremos].to_string(index=False))
com_dy = juntado_limpo.dropna(subset=["Percentual_Dividend_Yield_Mes"])
ordenado_dy_valido = com_dy.sort_values("Percentual_Dividend_Yield_Mes")
print("maiores dividend yield validos")
print(ordenado_dy_valido[colunas_extremos].tail(5).to_string(index=False))

peninsula = juntado_limpo[
    juntado_limpo["CNPJ_Fundo_Classe"] == "07.583.627/0001-61"
].sort_values("Data_Referencia")
print("historico peninsula")
print(peninsula[colunas_extremos].to_string(index=False))
dy_por_mes = complemento_limpo.copy()
dy_por_mes["mes"] = dy_por_mes["Data_Referencia"].str.slice(0, 7)
positivos = dy_por_mes[dy_por_mes["Percentual_Dividend_Yield_Mes"] > 0]

resumo_dy_mes = positivos.groupby("mes")["Percentual_Dividend_Yield_Mes"].agg(
    quantidade="count",
    mediana="median",
    percentil_95=lambda valores: valores.quantile(0.95),
    acima_0_05=lambda valores: (valores > 0.05).sum(),
    acima_0_5=lambda valores: (valores > 0.5).sum(),
)
print("dividend yield positivo por mes")
print(resumo_dy_mes.to_string())
