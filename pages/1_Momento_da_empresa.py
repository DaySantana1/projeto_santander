import streamlit as st
import pandas as pd
import plotly.express as px
from data_loader import load_transacoes
from utils import features_cashflow, classificar_momento

st.set_page_config(page_title="Momento da empresa", layout="wide")

PATH_TRANS = "data/transacoes.csv"

trans = load_transacoes(PATH_TRANS)
base = features_cashflow(trans)
perfil = classificar_momento(base)

st.title("Momento da empresa (detalhes)")

# Filtros
ids = sorted(perfil["ID"].unique())
id_sel = st.selectbox("Selecione a empresa", ids)

perfil_id = perfil[perfil["ID"]==id_sel].iloc[0]
st.write(f"**Momento atual**: {perfil_id['momento']}  |  Margem média (6m): {perfil_id['margem_med']:.1%}")

# Evolução mensal do caixa (receita, despesa, fluxo)
hist = base[base["ID"]==id_sel].sort_values("ano_mes")
fig = px.line(hist, x="ano_mes", y=["receita","despesa","fluxo_liq"])
fig.update_layout(title="Evolução mensal")
st.plotly_chart(fig, use_container_width=True)

mix = (trans[trans["id_pgto"]==id_sel]
       .groupby("ds_tran")["vl"].sum()
       .sort_values(ascending=False)
       .reset_index())

fig = px.pie(mix, names="ds_tran", values="vl", hole=0.45, title="Distribuição por tipo de transação")
st.plotly_chart(fig, use_container_width=True)

st.caption("Use esta página para validar a classificação comparando receita, despesa e mix de transações.")
