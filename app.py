import streamlit as st
import requests
import traceback

# =====================================
# CONFIG STREAMLIT
# =====================================

st.set_page_config(
    page_title="MAF - Melhor Amigo Financeiro",
    page_icon="💰",
    layout="wide"
)

st.title("💰 MAF - Melhor Amigo Financeiro")
st.write("APP INICIADO ✔")

# =====================================
# ESTADOS DO FLUXO
# =====================================

if "estado" not in st.session_state:
    st.session_state.estado = "esperando_inicio"

if "nome" not in st.session_state:
    st.session_state.nome = None

if "idade" not in st.session_state:
    st.session_state.idade = None

if "profissao" not in st.session_state:
    st.session_state.profissao = None

# =====================================
# OLLAMA CONFIG
# =====================================

OLLAMA_URL = "http://localhost:11434/api/generate"
MODELO = "llama3.2:1b"

# =====================================
# FUNÇÃO IA
# =====================================

def consultar_ollama(pergunta):

    contexto = f"""
Nome: {st.session_state.nome}
Idade: {st.session_state.idade}
Profissão: {st.session_state.profissao}
"""

    prompt = f"""
Você é o MAF - Assistente Financeiro.

Use o contexto do usuário:
{contexto}

Responda de forma simples e útil.

Pergunta:
{pergunta}
"""

    try:
        resposta = requests.post(
            OLLAMA_URL,
            json={
                "model": MODELO,
                "prompt": prompt,
                "stream": False
            },
            timeout=60
        )

        dados = resposta.json()

        return (
            dados.get("response")
            or dados.get("message", {}).get("content")
            or "Erro na resposta"
        )

    except Exception:
        return traceback.format_exc()

# =====================================
# CHAT
# =====================================

pergunta = st.chat_input("Digite sua mensagem...")

if pergunta:

    st.chat_message("user").write(pergunta)

    msg = pergunta.lower().strip()

    # =====================================
    # 1 - GATILHO INICIAL (OI / OLA)
    # =====================================

    if st.session_state.estado == "esperando_inicio":

        if msg in ["oi", "olá", "ola", "bom dia", "boa tarde", "boa noite"]:

            st.session_state.estado = "coletando_nome"

            st.chat_message("assistant").write(
                "Olá! 👋 Antes de começarmos, qual é o seu nome?"
            )
        else:

            st.chat_message("assistant").write(
                "Para começar, diga 'oi' ou 'olá' 😊"
            )

        st.stop()

    # =====================================
    # 2 - COLETAR NOME (SEM CONFUNDIR)
    # =====================================

    if st.session_state.estado == "coletando_nome":

        st.session_state.nome = pergunta
        st.session_state.estado = "coletando_idade"

        st.chat_message("assistant").write(
            f"Prazer {st.session_state.nome}! Qual sua idade?"
        )
        st.stop()

    # =====================================
    # 3 - COLETAR IDADE
    # =====================================

    if st.session_state.estado == "coletando_idade":

        st.session_state.idade = pergunta
        st.session_state.estado = "coletando_profissao"

        st.chat_message("assistant").write(
            "Perfeito! Qual sua profissão?"
        )
        st.stop()

    # =====================================
    # 4 - COLETAR PROFISSÃO
    # =====================================

    if st.session_state.estado == "coletando_profissao":

        st.session_state.profissao = pergunta
        st.session_state.estado = "chat"

        st.chat_message("assistant").write(
            f"Perfeito {st.session_state.nome}! Agora posso te ajudar com suas finanças 💰"
        )
        st.stop()

    # =====================================
    # 5 - CHAT NORMAL COM IA
    # =====================================

    with st.spinner("Consultando IA..."):
        resposta = consultar_ollama(pergunta)

    st.chat_message("assistant").write(resposta)