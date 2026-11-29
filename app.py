
import streamlit as st
import pandas as pd
import plotly.express as px
import math

# ==========================================
# CONFIGURACAO DA PAGINA
# ==========================================

st.set_page_config(
    page_title="Energy Monitor",
    page_icon="⚡",
    layout="wide"
)

st.title("⚡ ENERGY MONITOR")
st.caption("Sistema de análise de consumo de energia elétrica")
st.divider()

# ==========================================
# INICIALIZACAO
# ==========================================

if "equipamentos" not in st.session_state:
    st.session_state.equipamentos = []

if "proximo_id" not in st.session_state:
    st.session_state.proximo_id = 1

# ==========================================
# MENU
# ==========================================

st.sidebar.title("Menu")

pagina = st.sidebar.radio(
    "Navegação",
    ["Visão geral", "Equipamentos"]
)

# ==========================================
# CADASTRO DE EQUIPAMENTOS
# ==========================================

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

        tabela = pd.DataFrame(
            st.session_state.equipamentos
        )

        st.subheader("Tabela de equipamentos")

        st.dataframe(
            tabela.drop(columns=["ID"]),
            use_container_width=True,
            hide_index=True
        )

        if st.button(
            "🗑️ Limpar todos os equipamentos",
            type="secondary"
        ):

            st.session_state.equipamentos.clear()

            st.rerun()

    else:

        st.info("Nenhum equipamento cadastrado.")

# ==========================================
# VISAO GERAL E ANALISE ELETRICA
# ==========================================

else:

    st.header("Análise de consumo")

    if st.session_state.equipamentos:

        # ==================================
        # TABELA DE EQUIPAMENTOS
        # ==================================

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

        # ==================================
        # CALCULOS DE CONSUMO
        # ==================================

        potencia_total = tabela[
            "Potência total (W)"
        ].sum()

        potencia_instalada_kw = potencia_total / 1000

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

        # ==================================
        # CURVA DE DEMANDA
        # ==================================

        horas = list(range(24))
        demanda = []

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

        df_demanda = pd.DataFrame({
            "Hora": [f"{h:02d}:00" for h in horas],
            "Demanda (kW)": demanda
        })

        # ==================================
        # INDICADORES DE DEMANDA
        # ==================================

        demanda_maxima = df_demanda[
            "Demanda (kW)"
        ].max()

        energia_diaria = df_demanda[
            "Demanda (kW)"
        ].sum()

        demanda_media = energia_diaria / 24

        if demanda_maxima > 0:

            fator_carga = (
                demanda_media / demanda_maxima
            )

        else:

            fator_carga = 0

        # ==================================
        # FATOR DE DEMANDA
        # ==================================

        if potencia_instalada_kw > 0:

            fator_demanda = (
                demanda_maxima / potencia_instalada_kw
            )

        else:

            fator_demanda = 0

        # ==================================
        # INDICADORES PRINCIPAIS
        # ==================================

        st.subheader("Indicadores gerais")

        col1, col2, col3, col4, col5 = st.columns(5)

        col1.metric(
            "Potência instalada",
            f"{potencia_instalada_kw:.2f} kW"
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
            "Fator de demanda",
            f"{fator_demanda * 100:.2f}%"
        )

        st.divider()

        # ==================================
        # TABELA DE CONSUMO
        # ==================================

        st.subheader("Consumo por equipamento")

        st.dataframe(
            tabela.drop(columns=["ID"]),
            use_container_width=True,
            hide_index=True
        )

        # ==================================
        # GRAFICO DE CONSUMO MENSAL
        # ==================================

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

        st.divider()

        # ==================================
        # INDICADORES DE DEMANDA
        # ==================================

        st.subheader("Indicadores de Demanda")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Demanda máxima",
            f"{demanda_maxima:.2f} kW"
        )

        col2.metric(
            "Demanda média",
            f"{demanda_media:.2f} kW"
        )

        col3.metric(
            "Fator de carga",
            f"{fator_carga * 100:.2f}%"
        )

        col4.metric(
            "Energia diária",
            f"{energia_diaria:.2f} kWh"
        )

        horarios_pico = df_demanda.loc[
            df_demanda["Demanda (kW)"] == demanda_maxima,
            "Hora"
        ].tolist()

        if horarios_pico:

            st.info(
                "Horário(s) de pico: "
                + ", ".join(horarios_pico)
            )

        # ==================================
        # ANALISE DE CORRENTE ELETRICA
        # ==================================

        st.divider()

        st.header("⚡ Análise de Corrente Elétrica")

        st.write(
            "Comparação da corrente estimada para "
            "diferentes tensões de alimentação."
        )

        fator_potencia = st.slider(
            "Fator de potência",
            min_value=0.50,
            max_value=1.00,
            value=0.92,
            step=0.01
        )

        # Potencias em watts
        potencia_demanda_w = demanda_maxima * 1000
        potencia_instalada_w = potencia_total

        # Calculo simplificado monofasico
        corrente_demanda_127 = (
            potencia_demanda_w / (127 * fator_potencia)
        )

        corrente_demanda_220 = (
            potencia_demanda_w / (220 * fator_potencia)
        )

        corrente_instalada_127 = (
            potencia_instalada_w / (127 * fator_potencia)
        )

        corrente_instalada_220 = (
            potencia_instalada_w / (220 * fator_potencia)
        )

        # ==================================
        # RESULTADOS DA COMPARACAO
        # ==================================

        st.subheader("Corrente pela demanda máxima")

        col1, col2 = st.columns(2)

        col1.metric(
            "Corrente em 127 V",
            f"{corrente_demanda_127:.2f} A"
        )

        col2.metric(
            "Corrente em 220 V",
            f"{corrente_demanda_220:.2f} A"
        )

        st.subheader("Corrente pela potência instalada")

        col1, col2 = st.columns(2)

        col1.metric(
            "Corrente em 127 V",
            f"{corrente_instalada_127:.2f} A"
        )

        col2.metric(
            "Corrente em 220 V",
            f"{corrente_instalada_220:.2f} A"
        )

        # ==================================
        # GRAFICO COMPARATIVO
        # ==================================

        dados_corrente = pd.DataFrame({
            "Tensão": [
                "127 V",
                "220 V",
                "127 V",
                "220 V"
            ],
            "Corrente (A)": [
                corrente_demanda_127,
                corrente_demanda_220,
                corrente_instalada_127,
                corrente_instalada_220
            ],
            "Tipo": [
                "Demanda máxima",
                "Demanda máxima",
                "Potência instalada",
                "Potência instalada"
            ]
        })

        grafico_corrente = px.bar(
            dados_corrente,
            x="Tensão",
            y="Corrente (A)",
            color="Tipo",
            barmode="group",
            title="Comparação de corrente: 127 V x 220 V",
            text_auto=".2f"
        )

        st.plotly_chart(
            grafico_corrente,
            use_container_width=True
        )

        # ==================================
        # ANALISE DE POTENCIAS ELETRICAS
        # ==================================

        st.divider()

        st.header("⚡ Análise de Potências Elétricas")

        # Potencia ativa baseada na demanda maxima
        potencia_ativa = demanda_maxima

        # Potencia aparente
        potencia_aparente = (
            potencia_ativa / fator_potencia
        )

        # Potencia reativa
        potencia_reativa = (
            (potencia_aparente ** 2 - potencia_ativa ** 2) ** 0.5
        )

        st.write(
            "Resultados calculados considerando a demanda máxima "
            "e o fator de potência selecionado."
        )

        # ==================================
        # INDICADORES DE POTENCIA
        # ==================================

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Potência ativa (P)",
            f"{potencia_ativa:.2f} kW"
        )

        col2.metric(
            "Potência aparente (S)",
            f"{potencia_aparente:.2f} kVA"
        )

        col3.metric(
            "Potência reativa (Q)",
            f"{potencia_reativa:.2f} kVAr"
        )

        # ==================================
        # TRIANGULO DE POTENCIAS
        # ==================================

        st.subheader("Triângulo de Potências")

        dados_triangulo = pd.DataFrame({
            "Potência ativa (kW)": [
                0,
                potencia_ativa,
                potencia_ativa,
                0
            ],
            "Potência reativa (kVAr)": [
                0,
                0,
                potencia_reativa,
                0
            ]
        })

        grafico_triangulo = px.line(
            dados_triangulo,
            x="Potência ativa (kW)",
            y="Potência reativa (kVAr)",
            markers=True,
            title="Representação do triângulo de potências"
        )

        st.plotly_chart(
            grafico_triangulo,
            use_container_width=True
        )

        # ==================================
        # INTERPRETACAO
        # ==================================

        st.subheader("Interpretação dos resultados")

        st.write(
            f"A potência ativa calculada foi de "
            f"{potencia_ativa:.2f} kW."
        )

        st.write(
            f"A potência aparente foi de "
            f"{potencia_aparente:.2f} kVA."
        )

        st.write(
            f"A potência reativa foi de "
            f"{potencia_reativa:.2f} kVAr."
        )

        st.info(
            f"Com fator de potência de {fator_potencia:.2f}, "
            "o sistema apresenta uma relação entre potência ativa "
            "e aparente que pode ser analisada pelo triângulo "
            "de potências."
        )


        # ==================================
        # SIMULADOR DE CORRECAO DO FP
        # ==================================

        st.divider()

        st.header("🔧 Simulador de Correção do Fator de Potência")

        st.write(
            "Simule a compensação de potência reativa "
            "para melhorar o fator de potência."
        )

        fator_potencia_desejado = st.slider(
            "Fator de potência desejado",
            min_value=0.50,
            max_value=1.00,
            value=0.98,
            step=0.01,
            key="fp_desejado"
        )

        if fator_potencia_desejado < fator_potencia:

            st.warning(
                "O fator de potência desejado precisa ser igual "
                "ou maior que o fator de potência atual para "
                "simular uma compensação capacitiva."
            )

        else:

            # Angulos dos fatores de potencia
            angulo_atual = math.acos(fator_potencia)
            angulo_desejado = math.acos(fator_potencia_desejado)

            # Potencia reativa antes e depois da compensacao
            reativa_atual = (
                potencia_ativa * math.tan(angulo_atual)
            )

            reativa_desejada = (
                potencia_ativa * math.tan(angulo_desejado)
            )

            # Potencia reativa de compensacao
            potencia_compensacao = (
                reativa_atual - reativa_desejada
            )

            st.subheader("Resultados da simulação")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "FP atual",
                f"{fator_potencia:.2f}"
            )

            col2.metric(
                "FP desejado",
                f"{fator_potencia_desejado:.2f}"
            )

            col3.metric(
                "Compensação necessária",
                f"{potencia_compensacao:.2f} kVAr"
            )

            st.write(
                f"Potência reativa antes: "
                f"{reativa_atual:.2f} kVAr"
            )

            st.write(
                f"Potência reativa depois: "
                f"{reativa_desejada:.2f} kVAr"
            )

            # Grafico comparativo
            dados_correcao = pd.DataFrame({
                "Situação": [
                    "Antes da correção",
                    "Depois da correção"
                ],
                "Potência reativa (kVAr)": [
                    reativa_atual,
                    reativa_desejada
                ]
            })

            grafico_correcao = px.bar(
                dados_correcao,
                x="Situação",
                y="Potência reativa (kVAr)",
                color="Situação",
                title="Comparação da potência reativa"
            )

            st.plotly_chart(
                grafico_correcao,
                use_container_width=True
            )

            st.info(
                "Esta é uma simulação matemática de compensação "
                "reativa. O resultado não representa automaticamente "
                "o dimensionamento de um banco de capacitores real."
            )
        
        st.caption(
            "Cálculo simplificado: I = P / (V × FP). "
            "Modelo monofásico, com fator de potência configurável. "
            "Os resultados são estimativas acadêmicas e não "
            "substituem um projeto elétrico dimensionado."
        )

        # ==================================
        # GRAFICO DA CURVA DE DEMANDA
        # ==================================

        st.divider()

        st.subheader("Curva de Demanda - 24 horas")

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
            "Cadastre equipamentos para visualizar os cálculos."
        )
