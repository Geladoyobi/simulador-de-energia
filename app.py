
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Energy Monitor",
    page_icon="⚡",
    layout="wide"
)

st.title("⚡ ENERGY MONITOR")
st.caption("Sistema de análise de consumo de energia elétrica")
st.divider()

# INICIALIZAÇÃO
if "equipamentos" not in st.session_state:
    st.session_state.equipamentos = []

if "proximo_id" not in st.session_state:
    st.session_state.proximo_id = 1

# MENU
st.sidebar.title("Menu")

pagina = st.sidebar.radio(
    "Navegação",
    ["Visão geral", "Equipamentos"]
)

# =================================
# CADASTRO DE EQUIPAMENTOS
# =================================

if pagina == "Equipamentos":

    st.header("Cadastro de equipamentos")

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

        adicionar = st.form_submit_button(
            "Adicionar equipamento"
        )

        if adicionar:

            if (
                nome.strip()
                and potencia > 0
                and hora_fim > hora_inicio
            ):

                st.session_state.equipamentos.append({
                    "ID": st.session_state.proximo_id,
                    "Equipamento": nome,
                    "Potência (W)": potencia,
                    "Quantidade": quantidade,
                    "Início": hora_inicio,
                    "Término": hora_fim
                })

                st.session_state.proximo_id += 1

                st.success("Equipamento cadastrado!")

            else:
                st.warning(
                    "Verifique o nome, potência e horários."
                )

    st.divider()

    st.subheader("Equipamentos cadastrados")

    if st.session_state.equipamentos:

        # LISTAGEM INDIVIDUAL
        for equipamento in st.session_state.equipamentos:

            id_equipamento = equipamento["ID"]

            col1, col2 = st.columns([4, 1])

            with col1:

                st.write(
                    f"**{equipamento['Equipamento']}**"
                )

                st.caption(
                    f"Potência: {equipamento['Potência (W)']} W | "
                    f"Quantidade: {equipamento['Quantidade']} | "
                    f"Horário: {equipamento['Início']}h às "
                    f"{equipamento['Término']}h"
                )

            with col2:

                if st.button(
                    "🗑️ Excluir",
                    key=f"excluir_{id_equipamento}"
                ):

                    st.session_state.equipamentos = [
                        item
                        for item in st.session_state.equipamentos
                        if item["ID"] != id_equipamento
                    ]

                    st.rerun()

            st.divider()

        # TABELA
        tabela = pd.DataFrame(
            st.session_state.equipamentos
        )

        st.subheader("Tabela de equipamentos")

        st.dataframe(
            tabela.drop(columns=["ID"]),
            use_container_width=True,
            hide_index=True
        )

        # LIMPAR TODOS
        if st.button(
            "🗑️ Limpar todos os equipamentos",
            type="secondary"
        ):

            st.session_state.equipamentos.clear()

            st.rerun()

    else:

        st.info("Nenhum equipamento cadastrado.")

# =================================
# VISÃO GERAL E CONSUMO
# =================================

else:

    st.header("Análise de consumo")

    if st.session_state.equipamentos:

        tabela = pd.DataFrame(
            st.session_state.equipamentos
        )

        tabela["Potência total (W)"] = (
            tabela["Potência (W)"]
            * tabela["Quantidade"]
        )

        tabela["Horas/dia"] = (
            tabela["Término"]
            - tabela["Início"]
        )

        tabela["Consumo diário (kWh)"] = (
            tabela["Potência total (W)"]
            * tabela["Horas/dia"]
            / 1000
        )

        tabela["Consumo mensal (kWh)"] = (
            tabela["Consumo diário (kWh)"] * 30
        )

        potencia_total = tabela[
            "Potência total (W)"
        ].sum()

        consumo_diario = tabela[
            "Consumo diário (kWh)"
        ].sum()

        consumo_mensal = tabela[
            "Consumo mensal (kWh)"
        ].sum()

        tarifa = st.sidebar.number_input(
            "Tarifa de energia (R$/kWh)",
            min_value=0.0,
            value=0.80,
            step=0.05
        )

        custo_mensal = consumo_mensal * tarifa

        # INDICADORES
        col1, col2, col3, col4, col5 = st.columns(5)

        col1.metric(
            "Potência instalada",
            f"{potencia_total / 1000:.2f} kW"
        )

        col2.metric(
            "Consumo diário",
            f"{consumo_diario:.2f} kWh"
        )

        col3.metric(
            "Consumo mensal",
            f"{consumo_mensal:.2f} kWh"
        )

        col4.metric(
            "Custo estimado",
            f"R$ {custo_mensal:.2f}"
        )
        col5.metric(
    "Fator de Demanda",
    f"{fator_demanda * 100:.2f}%"
)
        st.divider()

        # TABELA DE CONSUMO
        st.subheader("Consumo por equipamento")

        st.dataframe(
            tabela.drop(columns=["ID"]),
            use_container_width=True,
            hide_index=True
        )

        # GRÁFICO
        st.subheader("Consumo mensal por equipamento")

        grafico = px.bar(
            tabela,
            x="Equipamento",
            y="Consumo mensal (kWh)",
            color="Equipamento",
            title="Energia consumida em 30 dias"
        )

        st.plotly_chart(
            grafico,
            use_container_width=True
        )

    else:

        st.info(
            "Cadastre equipamentos para visualizar os cálculos."
        )


# ==========================================
# CURVA DE DEMANDA DIÁRIA
# ==========================================

st.subheader("Curva de Demanda - 24 horas")

if st.session_state.equipamentos:

    horas = list(range(24))
    demanda = []

    # Calcula a potência utilizada em cada hora
    for hora in horas:

        potencia_hora = 0

        for eq in st.session_state.equipamentos:

            hora_inicio = eq["Início"]
            hora_fim = eq["Término"]

            potencia = eq["Potência (W)"]
            quantidade = eq["Quantidade"]

            if hora_inicio <= hora < hora_fim:
                potencia_hora += potencia * quantidade

        demanda.append(potencia_hora / 1000)

    # Cria tabela da demanda
    df_demanda = pd.DataFrame({
        "Hora": [f"{h:02d}:00" for h in horas],
        "Demanda (kW)": demanda
    })

    # ======================================
    # INDICADORES DE DEMANDA
    # ======================================

    demanda_maxima = df_demanda["Demanda (kW)"].max()

    energia_diaria = df_demanda["Demanda (kW)"].sum()

    demanda_media = energia_diaria / 24

    if demanda_maxima > 0:
        fator_carga = demanda_media / demanda_maxima
    else:
        fator_carga = 0

    # Identifica todos os horários de pico
    horarios_pico = df_demanda.loc[
        df_demanda["Demanda (kW)"] == demanda_maxima,
        "Hora"
    ].tolist()

    # ======================================
    # EXIBIÇÃO DOS INDICADORES
    # ======================================

    st.subheader("Indicadores de Demanda")

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "Demanda Máxima",
        f"{demanda_maxima:.2f} kW"
    )

    col2.metric(
        "Demanda Média",
        f"{demanda_media:.2f} kW"
    )

    col3.metric(
        "Fator de Carga",
        f"{fator_carga * 100:.2f}%"
    )

    col4.metric(
        "Energia Diária",
        f"{energia_diaria:.2f} kWh"
    )

    if horarios_pico:
        st.info(
            "Horário(s) de pico: "
            + ", ".join(horarios_pico)
        )

    # ======================================
    # GRÁFICO DA CURVA DE DEMANDA
    # ======================================

    fig_demanda = px.line(
        df_demanda,
        x="Hora",
        y="Demanda (kW)",
        markers=True,
        title="Demanda elétrica ao longo do dia"
    )

    fig_demanda.update_layout(
        xaxis_title="Horário",
        yaxis_title="Demanda (kW)",
        xaxis=dict(type="category"),
        hovermode="x unified"
    )

    st.plotly_chart(
        fig_demanda,
        use_container_width=True
    )

else:
    st.info(
        "Cadastre equipamentos para visualizar "
        "a curva de demanda."
    )



# =====================================
# INDICADORES DE DEMANDA
# =====================================

# Demanda máxima
demanda_maxima = df_demanda["Demanda (kW)"].max()

# Demanda média em 24 horas
energia_diaria = df_demanda["Demanda (kW)"].sum()
demanda_media = energia_diaria / 24

# Fator de carga
if demanda_maxima > 0:
    fator_carga = demanda_media / demanda_maxima
else:
    fator_carga = 0


# Horários de demanda máxima
horarios_pico = df_demanda.loc[
    df_demanda["Demanda (kW)"] == demanda_maxima,
    "Hora"
].tolist()

# Formatação dos horários
horarios_formatados = []

for h in horarios_pico:
    hora_texto = str(h).strip()

    # Remove o sufixo h, caso exista
    hora_texto = hora_texto.replace("h", "")

    # Caso esteja no formato HH:MM
    hora_texto = hora_texto.split(":")[0]

    try:
        hora = int(float(hora_texto))
        horarios_formatados.append(f"{hora:02d}h")
    except (ValueError, TypeError):
        horarios_formatados.append(str(h))

if horarios_formatados:
    st.info(
        "Horário(s) de pico: "
        + ", ".join(horarios_formatados)
    )

# ======================================
# FATOR DE DEMANDA
# ======================================

# Potência instalada em kW
potencia_instalada_kw = sum(
    eq["Potência (W)"] * eq["Quantidade"]
    for eq in st.session_state.equipamentos
) / 1000

# Calcula fator de demanda
if potencia_instalada_kw > 0:
    fator_demanda = demanda_maxima / potencia_instalada_kw
else:
    fator_demanda = 0
