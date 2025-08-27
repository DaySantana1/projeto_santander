import streamlit as st
import pandas as pd
import networkx as nx
from pyvis.network import Network
from streamlit.components.v1 import html
from data_loader import load_transacoes
import os

st.set_page_config(page_title="Cadeia de Valor", layout="wide")
st.title("Análise da Cadeia de Valor e Rede de Transações")

trans = load_transacoes()

if trans.empty:
    st.error("Dados de transações não encontrados.")
else:
    st.sidebar.header("Configurações do Grafo")
    peso_aresta = st.sidebar.selectbox("Peso das conexões", ["Valor Total", "Nº de Transações"])
    limite_conexoes = st.sidebar.slider("Exibir Top N Conexões", 50, 500, 150)

    if peso_aresta == "Valor Total":
        agg_edges = trans.groupby(['id_pgto', 'id_rcbe'])['vl'].sum().reset_index().rename(columns={'vl': 'weight'})
    else:
        agg_edges = trans.groupby(['id_pgto', 'id_rcbe']).size().reset_index(name='weight')

    top_edges = agg_edges.sort_values('weight', ascending=False).head(limite_conexoes)
    G = nx.from_pandas_edgelist(top_edges, 'id_pgto', 'id_rcbe', ['weight'], create_using=nx.DiGraph())

    if G.number_of_nodes() > 0:
        st.metric("Total de Empresas na Rede", G.number_of_nodes())
        
        betweenness = nx.betweenness_centrality(G, normalized=True)
        
        net = Network(height="750px", width="100%", bgcolor="#f4f6fb", font_color="#1f2430", directed=True, notebook=True)
        net.from_nx(G)

        max_b = max(betweenness.values()) if betweenness else 0
        for node in net.nodes:
            node_id = node["id"]
            b_value = betweenness.get(node_id, 0)
            node["value"] = 10 + 50 * (b_value / max_b if max_b > 0 else 0)
            node['title'] = f"ID: {node_id}<br>Intermediação: {b_value:.3f}"

        net.toggle_physics(True)
        
        try:
            path = "rede_temp.html"
            net.write_html(path, notebook=False)
            with open(path, "r", encoding="utf-8") as f:
                html_content = f.read()
            st.components.v1.html(html_content, height=800, scrolling=True)
            if os.path.exists(path): os.remove(path)
        except Exception as e:
            st.error(f"Erro ao renderizar o grafo: {e}")
    else:
        st.info("Nenhum dado para exibir.")
