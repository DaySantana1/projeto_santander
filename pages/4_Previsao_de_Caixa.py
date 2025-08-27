import streamlit as st
import pandas as pd
import plotly.express as px
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from utils import features_cashflow
from data_loader import load_transacoes

st.set_page_config(page_title="Previsão de Fluxo de Caixa", layout="wide")
st.title("Previsão de Fluxo de Caixa")

@st.cache_data
def process_data_for_forecast():
    trans = load_transacoes("data/transacoes.csv")
    if trans.empty: return pd.DataFrame()
    base = features_cashflow(trans)
    base['ano_mes'] = pd.to_datetime(base['ano_mes'])
    return base

base = process_data_for_forecast()

if not base.empty:
    id_selecionado = st.selectbox("Selecione a empresa para a previsão:", sorted(base["id"].unique()))
    n_meses_previsao = st.slider("Meses para prever:", 1, 12, 6)

    serie_temporal = base[base['id'] == id_selecionado][['ano_mes', 'fluxo_liq']].set_index('ano_mes').sort_index()
    
    if len(serie_temporal) > 3:
        model = ExponentialSmoothing(serie_temporal['fluxo_liq'], seasonal='add', seasonal_periods=6, trend='add', initialization_method="estimated").fit()
        previsao = model.forecast(n_meses_previsao)
        previsao_df = pd.DataFrame({'ano_mes': previsao.index, 'previsao_fluxo': previsao.values})

        fig = px.line(serie_temporal.reset_index(), x='ano_mes', y='fluxo_liq', labels={'fluxo_liq': 'Histórico'})
        fig.add_scatter(x=previsao_df['ano_mes'], y=previsao_df['previsao_fluxo'], mode='lines', name='Previsão', line=dict(dash='dash'))
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("Dados insuficientes para previsão (mínimo 4 meses).")
