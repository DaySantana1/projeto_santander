import streamlit as st
import pandas as pd
import networkx as nx
from pyvis.network import Network
from streamlit.components.v1 import html
from data_loader import load_transacoes

st.set_page_config(page_title="Cadeia de valor", layout="wide")
st.title("Cadeia de valor e análise de rede")

PATH_TRANS = "data/transacoes.csv"
trans = load_transacoes(PATH_TRANS)

# Configurações
col1, col2 = st.columns(2)
peso = col1.selectbox("Peso das arestas", ["valor total", "nº transações"])
direcionado = col2.selectbox("Tipo de grafo", ["Direcionado","Não-direcionado"]) == "Direcionado"
limite_parceiros = st.slider("Qtde. de parceiros no grafo (mais relevantes)", 20, 300, 120, 10)

# Agregação: usamos apenas id_pgto como nó
if peso == "valor total":
    agg = trans.groupby(["id_pgto"])["vl"].sum().reset_index()
else:
    agg = trans.groupby(["id_pgto"])["vl"].size().reset_index(name="vl")

# Top-N por valor/nº
agg = agg.sort_values("vl", ascending=False).head(limite_parceiros)

# Criar grafo
G = nx.Graph()
for _, r in agg.iterrows():
    G.add_node(r["id_pgto"], weight=float(r["vl"]))

# Centralidades
deg = nx.degree_centrality(G)
bet = nx.betweenness_centrality(G, normalized=True)
clo = nx.closeness_centrality(G)

cent_df = pd.DataFrame({
    "ID": list(G.nodes()),
    "degree": [deg[n] for n in G.nodes()],
    "betweenness": [bet[n] for n in G.nodes()],
    "closeness": [clo[n] for n in G.nodes()],
}).sort_values("betweenness", ascending=False)

st.subheader("Top 15 nós por betweenness (intermediadores)")
st.dataframe(cent_df.head(15), use_container_width=True)

# Visualização PyVis
net = Network(height="650px", width="100%", bgcolor="#f4f6fb", font_color="#1f2430", directed=direcionado)

max_b = max(cent_df["betweenness"]) if len(cent_df) else 1e-6

for n in G.nodes():
    size = 10 + 40 * (bet[n]/max_b if max_b > 0 else 0)
    net.add_node(n, label=n[:6], title=f"ID: {n}<br>deg:{deg[n]:.3f}<br>bet:{bet[n]:.3f}", value=size)

# Como não há edges reais, opcional: criar edges fictícios ou omitir
# for u,v,d in G.edges(data=True):
#     net.add_edge(u, v, value=float(d.get("weight",1.0)))

net.toggle_physics(True)

# Gera HTML interno e renderiza no Streamlit

net.write_html("rede_temp.html", notebook=False)

# Lê e injeta o HTML no Streamlit
with open("rede_temp.html", "r", encoding="utf-8") as f:
    html(f.read(), height=680, scrolling=True)


st.caption("Medidas de centralidade: degree (conectividade), betweenness (intermediação), closeness (proximidade).")
