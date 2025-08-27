import streamlit as st
import pandas as pd
import plotly.express as px
from data_loader import load_empresas, load_transacoes
from utils import features_cashflow, classificar_momento, cluster_receita_despesa

st.set_page_config(page_title="Análise de Perfil das Empresas", layout="wide")

# Carrega o CSS customizado
with open("styles.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Função para carregar e processar os dados (agora do Excel)
@st.cache_data
def load_data():
    # --- CORREÇÃO APLICADA AQUI ---
    # As funções agora são chamadas sem argumentos, pois os caminhos
    # estão definidos dentro de data_loader.py
    empresas = load_empresas()
    trans = load_transacoes()
    
    if empresas.empty or trans.empty:
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame()
    
    base = features_cashflow(trans)
    perfil = classificar_momento(base)
    perfil_cluster, _ = cluster_receita_despesa(perfil)
    return empresas, base, perfil, perfil_cluster

empresas, base, perfil, perfil_cluster = load_data()

st.markdown('<div class="big-title">Análise de Perfil das Empresas</div>', unsafe_allow_html=True)

if perfil.empty:
    st.error("Não foi possível carregar os dados. Verifique as mensagens de erro acima e seu arquivo Excel.")
else:
    # KPIs Globais
    col1, col2, col3 = st.columns(3)
    dist = perfil["momento"].value_counts(normalize=True)
    with col1:
        st.markdown('<div class="kpi-card">', unsafe_allow_html=True)
        st.metric("Total de empresas analisadas", perfil['id'].nunique())
        st.markdown('</div>', unsafe_allow_html=True)
    with col2:
        st.markdown('<div class="kpi-card">', unsafe_allow_html=True)
        st.metric("Momento predominante", dist.idxmax(), f"{(dist.max() * 100):.1f}% do total")
        st.markdown('</div>', unsafe_allow_html=True)
    with col3:
        saldo_med = empresas.groupby("id")["vl_sldo"].last().mean()
        st.markdown('<div class="kpi-card">', unsafe_allow_html=True)
        st.metric("Saldo médio por empresa", f"R$ {saldo_med:,.0f}".replace(",", "."))
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("---")
    
    # Análises Globais
    st.header("Visão Geral do Universo de Empresas")
    c1, c2 = st.columns([1, 2])
    with c1:
        st.subheader("Distribuição por Momento")
        pie_df = perfil["momento"].value_counts().reset_index()
        fig_pie = px.pie(pie_df, values="count", names="momento", hole=0.4)
        st.plotly_chart(fig_pie, use_container_width=True)
    with c2:
        st.subheader("Clusters de Receita vs. Despesa")
        fig_scatter = px.scatter(perfil_cluster, x="cx_receita", y="cx_despesa", color="momento", hover_data=["id"])
        st.plotly_chart(fig_scatter, use_container_width=True)

    st.markdown("---")

    # Análise Individual
    st.header("Análise Detalhada por Empresa")
    id_selecionado = st.selectbox("Selecione a empresa para análise:", sorted(perfil["id"].unique()))
    
    perfil_id = perfil[perfil["id"] == id_selecionado].iloc[0]
    st.write(f"**Momento Atual:** {perfil_id['momento']} | **Margem Média:** {perfil_id['margem_med']:.1%}")
    
    hist_empresa = base[base["id"] == id_selecionado].sort_values("ano_mes")
    fig_line = px.line(hist_empresa, x="ano_mes", y=["receita", "despesa", "fluxo_liq"], title=f"Histórico Financeiro da Empresa {id_selecionado}")
    st.plotly_chart(fig_line, use_container_width=True)
