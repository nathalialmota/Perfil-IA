import streamlit as st
import time
import pandas as pd
import plotly.express as px

from perguntas import QUESTOES
from datetime import datetime
from perfis import PERFIS
from database import (
    criar_banco,
    salvar_candidato,
    listar_candidatos
)

# =====================
# CONFIGURAÇÃO
# =====================

st.set_page_config(
    page_title="Perfil IA",
    page_icon="🤖",
    layout="centered"
)

col1, col2, col3 = st.columns([1, 2, 1])

with col2:
    st.image(
        "logo.png",
        width=380
    )


# =====================
# BANCO DE DADOS
# =====================

criar_banco()

# =====================
# FUNÇÃO INICIAL
# =====================

def mensagem_inicial():
    return [
        {
            "role": "assistant",
            "content": (
                "Olá! 👋\n\n"
                "Sou o Perfil IA.\n\n"
                "Vou identificar seu perfil comportamental "
                "utilizando a metodologia DISC.\n\n"
                "Primeiro, qual é o seu nome?"
            )
        }
    ]

# =====================
# ESTADOS
# =====================

if "nome" not in st.session_state:
    st.session_state.nome = None

if "indice" not in st.session_state:
    st.session_state.indice = 0

if "finalizado" not in st.session_state:
    st.session_state.finalizado = False

if "resultado_final" not in st.session_state:
    st.session_state.resultado_final = None

if "pontuacao" not in st.session_state:
    st.session_state.pontuacao = {
        "D": 0,
        "I": 0,
        "S": 0,
        "C": 0
    }

if "messages" not in st.session_state:
    st.session_state.messages = mensagem_inicial()

# =====================
# MOSTRAR CHAT
# =====================

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if (
    st.session_state.finalizado
    and st.session_state.resultado_final is not None
):

    st.subheader("📊 Distribuição DISC")

    fig = px.pie(
        st.session_state.resultado_final,
        values="Percentual",
        names="Perfil",
        hole=0.40,
        color="Perfil",
        color_discrete_map={
            "Dominância": "#C0392B",
            "Influência": "#D4AC0D",
            "Estabilidade": "#1E8449",
            "Conformidade": "#2874A6"
        }
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label"
    )

    fig.update_layout(
        height=300,
        showlegend=False,
        margin=dict(
            t=10,
            b=10,
            l=10,
            r=10
        )
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

# =====================
# INPUT
# =====================

entrada = st.chat_input(
    "Digite seu nome ou responda A, B, C ou D",
    key="chat_perfil"
)

if entrada:

    # =====================
    # REINICIAR
    # =====================

    if entrada.lower() in ["/reiniciar", "reiniciar"]:

        st.session_state.nome = None
        st.session_state.indice = 0
        st.session_state.finalizado = False
        st.session_state.resultado_final = None
        st.session_state.pontuacao = {
            "D": 0,
            "I": 0,
            "S": 0,
            "C": 0
        }
        st.session_state.messages = mensagem_inicial()

        st.rerun()


    # =====================
    # CAPTURA NOME
    # =====================

    if st.session_state.nome is None:

        st.session_state.nome = entrada

        pergunta = QUESTOES[0]

        texto = (
            f"Prazer, {entrada}! 😊\n\n"
            f"**Pergunta 1 de {len(QUESTOES)}**\n\n"
            f"{pergunta['pergunta']}\n\n"
        )

        for letra, alternativa in pergunta["alternativas"].items():
            texto += f"**{letra}** - {alternativa['texto']}\n\n"

        texto += "\nDigite apenas A, B, C ou D."

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": texto
            }
        )

        st.rerun()
        st.stop()

    # =====================
    # MOSTRAR MENSAGEM USUÁRIO
    # =====================

    st.session_state.messages.append(
        {
            "role": "user",
            "content": entrada
        }
    )

    # =====================
    # VALIDAR RESPOSTA
    # =====================

    resposta = entrada.upper().strip()

    if resposta not in ["A", "B", "C", "D"]:

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": "Por favor, responda apenas A, B, C ou D."
            }
        )

        st.rerun()

    # =====================
    # PROCESSAR RESPOSTA
    # =====================

    if st.session_state.indice >= len(QUESTOES):
        st.stop()

    pergunta_atual = QUESTOES[
        st.session_state.indice
    ]

    perfil = pergunta_atual["alternativas"][
        resposta
    ]["perfil"]

    st.session_state.pontuacao[perfil] += 1

    st.session_state.indice += 1

    # =====================
    # PRÓXIMA PERGUNTA
    # =====================

    if st.session_state.indice < len(QUESTOES):

        proxima = QUESTOES[
            st.session_state.indice
        ]

        progresso = int(
            ((st.session_state.indice + 1) / len(QUESTOES)) * 100
        )

        texto = (
            f"✅ Resposta registrada.\n\n"
            f"📊 Progresso: {st.session_state.indice + 1}/{len(QUESTOES)} ({progresso}%)\n\n"
            f"**Pergunta {st.session_state.indice + 1} "
            f"de {len(QUESTOES)}**\n\n"
            f"{proxima['pergunta']}\n\n"
        )

        for letra, alternativa in proxima["alternativas"].items():
            texto += (
                f"**{letra}** - "
                f"{alternativa['texto']}\n\n"
            )

        texto += "\nDigite apenas A, B, C ou D."

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": texto
            }
        )

        st.rerun()

    # =====================
    # RESULTADO FINAL
    # =====================

    else:

        st.session_state.finalizado = True

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": (
                    "🤖 Analisando suas respostas...\n\n"
                    "🔍 Identificando padrões comportamentais...\n\n"
                    "📊 Gerando relatório DISC..."
                )
            }
        )

        time.sleep(2)

        resultado = st.session_state.pontuacao

        ordenado = sorted(
            resultado.items(),
            key=lambda x: x[1],
            reverse=True
        )

        principal = ordenado[0][0]
        secundario = ordenado[1][0]

        total = sum(resultado.values())

        percentuais = {
            k: round((v / total) * 100, 1)
            for k, v in resultado.items()
        }

        dados_grafico = pd.DataFrame({
            "Perfil": [
                "Dominância",
                "Influência",
                "Estabilidade",
                "Conformidade"
            ],
            "Percentual": [
                percentuais["D"],
                percentuais["I"],
                percentuais["S"],
                percentuais["C"]
            ]
        })

        fig = px.pie(
            dados_grafico,
            values="Percentual",
            names="Perfil",
            title="Distribuição DISC",
            hole=0.35
        )

        fig.update_layout(
            height=450
        )

        texto = f"""
# 🎯 Perfil Comportamental Identificado

Olá, {st.session_state.nome}! 👋

Sua análise foi concluída com sucesso.

## Perfil Principal

{PERFIS[principal]['nome']}

{PERFIS[principal]['descricao']}

## Perfil Secundário

{PERFIS[secundario]['nome']}

## Pontos Fortes

• {PERFIS[principal]['pontos_fortes'][0]}
• {PERFIS[principal]['pontos_fortes'][1]}
• {PERFIS[principal]['pontos_fortes'][2]}
• {PERFIS[principal]['pontos_fortes'][3]}

## Áreas de Maior Compatibilidade

• {PERFIS[principal]['areas'][0]}
• {PERFIS[principal]['areas'][1]}
• {PERFIS[principal]['areas'][2]}
• {PERFIS[principal]['areas'][3]}

---

Digite **reiniciar** para realizar uma nova avaliação.
"""

        salvar_candidato(
            st.session_state.nome,
            principal,
            secundario,
            percentuais,
            texto
        )

        # st.session_state.resultado_final = {
        #     "texto": texto,
        #     "principal": principal,
        #     "secundario": secundario,
        #     "percentuais": percentuais
        # }

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": texto
            }
        )

        st.session_state.resultado_final = dados_grafico

        st.rerun()

# =====================
# ÁREA DO RECRUTADOR
# =====================

st.divider()

if st.checkbox("👔 Área do Recrutador"):

    candidatos = listar_candidatos()
    st.metric(
        "👥 Candidatos Avaliados",
        len(candidatos)
    )

    if candidatos:
        dominancia = 0
        influencia = 0
        estabilidade = 0
        conformidade = 0

        for candidato in candidatos:

            perfil = candidato[1]

            if perfil == "D":
                dominancia += 1

            elif perfil == "I":
                influencia += 1

            elif perfil == "S":
                estabilidade += 1

            elif perfil == "C":
                conformidade += 1
        
        dados_dashboard = pd.DataFrame({
    "Perfil": [
        "Dominância",
        "Influência",
        "Estabilidade",
        "Conformidade"
    ],
    "Quantidade": [
        dominancia,
        influencia,
        estabilidade,
        conformidade
    ]
})

        fig_dashboard = px.pie(
            dados_dashboard,
            values="Quantidade",
            names="Perfil",
            hole=0.35,
            color="Perfil",
            color_discrete_map={
                "Dominância": "#C0392B",
                "Influência": "#D4AC0D",
                "Estabilidade": "#1E8449",
                "Conformidade": "#2874A6"
            }
        )

        fig_dashboard.update_layout(
            height=280,
            showlegend=True,
            margin=dict(
                t=10,
                b=10,
                l=10,
                r=10
            )
        )

        st.subheader("📊 Distribuição dos Perfis")

        st.plotly_chart(
            fig_dashboard,
            width="stretch"
        )

        df = pd.DataFrame(
            candidatos,
            columns=[
                "Nome",
                "Perfil Principal",
                "Perfil Secundário",
                "Dominância",
                "Influência",
                "Estabilidade",
                "Conformidade",
                "Data"
            ]
        )

        st.dataframe(
            df,
            use_container_width=True
        )

        nomes = [c[0] for c in candidatos]

        selecionado = st.selectbox(
            "Selecionar candidato",
            nomes
        )

        st.write(f"Você selecionou: {selecionado}"
        )

        candidato = next(
            c for c in candidatos
            if c[0] == selecionado
        )

        st.subheader("📋 Perfil do Candidato")

        st.write(
            f"**Perfil Principal:** {PERFIS[candidato[1]]['nome']}"
        )

        st.write(
            f"**Perfil Secundário:** {PERFIS[candidato[2]]['nome']}"
        )

        st.write(
            f"🟥 Dominância: {candidato[3]}%"
        )

        st.write(
            f"🟨 Influência: {candidato[4]}%"
        )

        st.write(
            f"🟩 Estabilidade: {candidato[5]}%"
        )

        st.write(
            f"🟦 Conformidade: {candidato[6]}%"
        )

        data = datetime.strptime(
            candidato[7],
            "%Y-%m-%d %H:%M:%S"
        )

        st.write(
            f"📅 Avaliação realizada em: {data.strftime('%d/%m/%Y às %H:%M')}"
        )

    else:

        st.info(
            "Nenhum candidato cadastrado."
        )