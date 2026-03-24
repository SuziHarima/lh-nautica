import pandas as pd

tb_vendas = "vendas_2023_2024.csv"
df_vendas = pd.read_csv(tb_vendas)
df_vendas["sale_date"] = pd.to_datetime(df_vendas["sale_date"], format="mixed", dayfirst=True, errors="coerce")

print(df_vendas.info())
print(df_vendas)

df_vendas.to_csv("vendas.csv", index=False)