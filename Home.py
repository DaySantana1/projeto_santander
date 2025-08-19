import streamlit as st
import pandas as pd
import plotly.express as px
from data_loader import load_empresas, load_transacoes, resumo_universo
from utils import features_cashflow, classificar_momento, cluster_receita_despesa

st.set_page_config(page_title="Análise de Perfil das Empresas", layout="wide")
with open("styles.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# st.sidebar.title("Menu")
# st.sidebar.markdown("**Cadeia de valor** ➜ na aba ao lado\n\n**Momento da empresa** ➜ na primeira página")

# --- caminhos dos seus CSVs (ajuste aqui) ---
PATH_EMPRESAS = "data/empresas.csv"
PATH_TRANS = "data/transacoes.csv"

empresas = load_empresas(PATH_EMPRESAS)
trans    = load_transacoes(PATH_TRANS)

# Derivações
base = features_cashflow(trans)
perfil = classificar_momento(base)
perfil_cluster, _ = cluster_receita_despesa(perfil)

# KPIs
resumo = resumo_universo(empresas, trans)

st.markdown('<div class="big-title">Análise de Perfil das Empresas</div>', unsafe_allow_html=True)
c1, c2, c3 = st.columns([1,1,1])
with c1:
    st.markdown('<div class="kpi-card">', unsafe_allow_html=True)
    st.metric("Total de empresas analisadas", f"{resumo['total_empresas']:,}".replace(",","."))
    st.markdown('</div>', unsafe_allow_html=True)
with c2:
    dist = perfil["momento"].value_counts(normalize=True)
    maior_momento = dist.idxmax() if len(dist)>0 else "-"
    share = f"{(dist.max()*100):.0f}%" if len(dist)>0 else "-"
    st.markdown('<div class="kpi-card">', unsafe_allow_html=True)
    st.metric("Maior participação por momento", share, help=f"Momento: {maior_momento}")
    st.markdown('</div>', unsafe_allow_html=True)
with c3:
    saldo_med = empresas.groupby("ID")["vl_sldo"].last().mean() if "vl_sldo" in empresas else 0
    st.markdown('<div class="kpi-card">', unsafe_allow_html=True)
    st.metric("Saldo médio por empresa", f"R$ {saldo_med:,.0f}".replace(",","."))
    st.markdown('</div>', unsafe_allow_html=True)

# Gráficos superiores
c4, c5 = st.columns([1,1])
with c4:
    st.subheader("Comparativo por momento")
    pie_df = perfil["momento"].value_counts().reset_index()
    pie_df.columns = ["momento","qtde"]
    fig = px.pie(pie_df, values="qtde", names="momento", hole=0.55)
    st.plotly_chart(fig, use_container_width=True)
with c5:
    st.subheader("Transação média por mês (geral)")
    mens = base.groupby("ano_mes")[["receita","despesa"]].mean().reset_index()
    fig = px.bar(mens, x="ano_mes", y=["receita","despesa"], barmode="group")
    st.plotly_chart(fig, use_container_width=True)

# Série temporal (média)
st.subheader("Fluxo líquido médio ao longo do tempo")
serie = base.groupby("ano_mes")["fluxo_liq"].mean().reset_index()
fig = px.line(serie, x="ano_mes", y="fluxo_liq")
st.plotly_chart(fig, use_container_width=True)

# Scatter de clusters
st.subheader("Clusters de empresas por Receita x Despesa")
momento_sel = st.selectbox("Momento", options=["Todos"] + sorted(perfil_cluster["momento"].unique()))
plot_df = perfil_cluster if momento_sel=="Todos" else perfil_cluster[perfil_cluster["momento"]==momento_sel]
fig = px.scatter(plot_df, x="cx_receita", y="cx_despesa", color="momento", hover_data=["ID","margem_med"])
fig.update_layout(xaxis_title="Receita média (6m)", yaxis_title="Despesa média (6m)")
st.plotly_chart(fig, use_container_width=True)

st.caption("Dica: refine a regra de classificação em `utils.py` conforme seu domínio (margem, volatilidade, sazonalidade etc.).")
