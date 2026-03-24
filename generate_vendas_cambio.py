import pandas as pd
from datetime import datetime, timedelta

df_vendas = pd.read_csv("vendas.csv")
df_custos = pd.read_csv("custo_importacao_com_historico.csv")

# corrigir possíveis cabeçalhos duplicados
df_custos = df_custos[df_custos["product_id"] != "product_id"]
df_vendas = df_vendas.rename(columns={"id_product" : "product_id"})

# transformar em datas
df_vendas["sale_date"] = pd.to_datetime(df_vendas["sale_date"])
df_custos["start_date"] = pd.to_datetime(df_custos["start_date"])

# ordenar por data
df_vendas = df_vendas.sort_values("sale_date")
df_custos = df_custos.sort_values("start_date")


# merge por data
df = pd.merge_asof(
    df_vendas,
    df_custos,
    left_on="sale_date",
    right_on="start_date",
    by="product_id",
    direction="backward"
)

# câmbio 
df_cambio = pd.read_csv("cambio_cache.csv", index_col=0)

exchange_cache = df_cambio[ df_cambio.columns[0] ].to_dict()
df["sale_date"] = pd.to_datetime(df["sale_date"])
df["date_key"] = df["sale_date"].dt.strftime("%Y-%m-%d")
df["exchange_rate"] = df["date_key"].map(exchange_cache)

print(df[["sale_date", "exchange_rate"]].head(n = 30))

# criar novo arquivo csv
df.to_csv("vendas_cambio.csv", index=False)