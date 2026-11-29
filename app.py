
import streamlit as st

# Configuração da página
st.set_page_config(
    page_title="Energy Monitor",
    page_icon="⚡",
    layout="wide"
)

# Título
st.title("⚡ ENERGY MONITOR")
st.subheader("Sistema de análise de consumo de energia elétrica")

st.divider()

# Indicadores iniciais
col1, col2, col3 = st.columns(3)

col1.metric("Potência instalada", "0 kW")
col2.metric("Consumo mensal", "0 kWh")
col3.metric("Custo estimado", "R$ 0,00")

st.divider()

st.info(
    "Bem-vindo ao simulador! "
    "Em breve você poderá cadastrar equipamentos "
    "e analisar o consumo energético."
)
