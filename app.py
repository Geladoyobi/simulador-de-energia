
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Energy Monitor",
    page_icon="⚡",
    layout="wide"
)

# Estilo e título
st.title("⚡ ENERGY MONITOR")
st.caption("Sistema de análise de consumo de energia elétrica")
st.divider()

# Inicialização da lista de equipamentos
if "equipamentos" not in st.session_state:
    st.session_state.equipamentos = []

# Menu lateral
st.sidebar.title("Menu")
pagina = st.sidebar.radio(
    "Navegação",
    ["Visão geral", "Equipamentos"]
)

# Página de equipamentos
if pagina == "Equipamentos":

    st.header("Cadastro de equipamentos")
    st.write("Adicione as cargas elétricas do estabelecimento.")

    with st.form("form_equipamentos"):

        nome = st.text_input("Nome do equipamento")

        potencia = st.number_input(
            "Potência (W)",
            min_value=0.0,
            value=100.0
        )

        quantidade = st.number_input(
            "Quantidade",
            min_value=1,
            value=1,
            step=1
        )

        hora_inicio = st.number_input(
            "Hora de início",
            min_value=0,
            max_value=23,
            value=8
        )

        hora_fim = st.number_input(
            "Hora de término",
            min_value=1,
            max_value=24,
            value=18
        )

        adicionar = st.form_submit_button("Adicionar equipamento")

        if adicionar:
            if nome.strip() and hora_fim > hora_inicio:
                st.session_state.equipamentos.append({
                    "Equipamento": nome,
                    "Potência (W)": potencia,
                    "Quantidade": quantidade,
                    "Início": hora_inicio,
                    "Término": hora_fim
                })
                st.success("Equipamento cadastrado!")
            elif not nome.strip():
                st.warning("Digite o nome do equipamento.")
            else:
                st.warning("O horário final deve ser maior que o inicial.")

    st.subheader("Equipamentos cadastrados")

    if st.session_state.equipamentos:
        tabela = pd.DataFrame(st.session_state.equipamentos)
        st.dataframe(tabela, use_container_width=True)

        if st.button("Remover último equipamento"):
            st.session_state.equipamentos.pop()
            st.rerun()

        if st.button("Limpar todos os equipamentos"):
            st.session_state.equipamentos.clear()
            st.rerun()

    else:
        st.info("Nenhum equipamento cadastrado.")

# Página inicial
else:

    st.header("Visão geral")

    if st.session_state.equipamentos:
        tabela = pd.DataFrame(st.session_state.equipamentos)

        potencia_total = (
            tabela["Potência (W)"] * tabela["Quantidade"]
        ).sum()

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Potência instalada",
            f"{potencia_total / 1000:.2f} kW"
        )

        col2.metric(
            "Equipamentos",
            len(tabela)
        )

        col3.metric(
            "Potência total",
            f"{potencia_total:.0f} W"
        )

        st.subheader("Resumo dos equipamentos")
        st.dataframe(tabela, use_container_width=True)

    else:
        col1, col2, col3 = st.columns(3)

        col1.metric("Potência instalada", "0 kW")
        col2.metric("Equipamentos", "0")
        col3.metric("Potência total", "0 W")

        st.info("Cadastre equipamentos para visualizar os indicadores.")
