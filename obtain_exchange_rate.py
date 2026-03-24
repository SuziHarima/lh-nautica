import pandas as pd
import requests
import time
from datetime import datetime, timedelta

def get_exchange_rate(date):
    url = f"https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/CotacaoDolarDia(dataCotacao='{date}')?$format=json"
    response = requests.get(url)
    
    if response.status_code == 200:
        data = response.json()
        if len(data["value"]) > 0:
            return data["value"][0]["cotacaoVenda"]
    return None

def get_exchange_rate_with_fallback(date):
    for i in range(5):  # tenta até 5 dias anteriores
        date_str = date.strftime("%m-%d-%Y")
        rate = get_exchange_rate(date_str)
        if rate:
            return rate
        date = date - timedelta(days=1)
    return None


df_vendas = pd.read_csv("vendas.csv")
df_custos = pd.read_csv("custo_importacao_com_historico.csv")

# corrigir possíveis cabeçalhos duplicados
df_custos = df_custos[df_custos["product_id"] != "product_id"]
df_vendas = df_vendas.rename(columns={"id_product" : "product_id"})

# transformar em datas
df_vendas["sale_date"] = pd.to_datetime(df_vendas["sale_date"])
df_custos["start_date"] = pd.to_datetime(df_custos["start_date"])

# Ordenação 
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

# verificar datas únicas
unique_dates = df["sale_date"].dt.date.unique()

# guardar no cache
exchange_cache = {}

for d in unique_dates:
    print(f"Buscando câmbio para {d}...")
    rate = get_exchange_rate_with_fallback(pd.to_datetime(d))
    exchange_cache[d] = rate
    time.sleep(0.2)  # evitar sobrecarga na API

print("Cache pronto!")

# mapear no dataframe
df["exchange_rate"] = df["sale_date"].dt.date.map(exchange_cache)

# criar aquivo csv
pd.Series(exchange_cache).to_csv("cambio_cache.csv")
