import streamlit as st
import pandas as pd
import networkx as nx
import plotly.graph_objects as go
from data_loader import load_transacoes

st.set_page_config(page_title="Análise de Rede", layout="wide")
st.title("Análise de Rede de Transações (Plotly)")

trans = load_transacoes("data/transacoes.csv")

if not trans.empty:
    min_valor = st.slider("Filtrar por valor mínimo da transação (R$)", 0, int(trans['vl'].max()), int(trans['vl'].quantile(0.8)))
    trans_filtrado = trans[trans['vl'] >= min_valor]
    
    if not trans_filtrado.empty:
        G = nx.from_pandas_edgelist(trans_filtrado, 'id_pgto', 'id_rcbe', create_using=nx.DiGraph())
        pos = nx.spring_layout(G, k=0.5, iterations=50)
        
        edge_x, edge_y = [], []
        for edge in G.edges():
            edge_x.extend([pos[edge[0]][0], pos[edge[1]][0], None])
            edge_y.extend([pos[edge[0]][1], pos[edge[1]][1], None])

        edge_trace = go.Scatter(x=edge_x, y=edge_y, line=dict(width=0.5, color='#888'), hoverinfo='none', mode='lines')

        node_x, node_y, node_text, node_size = [], [], [], []
        for node in G.nodes():
            node_x.append(pos[node][0])
            node_y.append(pos[node][1])
            node_text.append(f'ID: {node}<br># Conexões: {G.degree(node)}')
            node_size.append(G.degree(node) * 5 + 10)

        node_trace = go.Scatter(x=node_x, y=node_y, mode='markers', hoverinfo='text', text=node_text,
            marker=dict(showscale=True, colorscale='YlGnBu', size=node_size, color=[G.degree(node) for node in G.nodes()],
                        colorbar=dict(thickness=15, title='Nº de Conexões')))

        fig = go.Figure(data=[edge_trace, node_trace],
                     layout=go.Layout(title='Rede de Interações Financeiras', showlegend=False, hovermode='closest',
                                      margin=dict(b=0,l=0,r=0,t=40),
                                      xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                                      yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)))
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("Nenhuma transação encontrada para o filtro.")
