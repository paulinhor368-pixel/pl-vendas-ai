import streamlit as st
from google import genai
import hmac

st.set_page_config(
    page_title="PL Vendas AI 2.0",
    page_icon="🛒",
    layout="wide"
)

st.title("🛒 PL VENDAS AI 2.0")
st.caption("TikTok Shop | Kwai | Instagram")

# Proteção de acesso
if "APP_PASSWORD" not in st.secrets:
    st.warning("Configure APP_PASSWORD nos Secrets.")
    st.stop()

if not st.session_state.get("autorizado", False):
    senha = st.text_input("Senha de acesso", type="password")
    if st.button("Entrar"):
        if hmac.compare_digest(senha, str(st.secrets["APP_PASSWORD"])):
            st.session_state.autorizado = True
            st.rerun()
        else:
            st.error("Senha incorreta.")
    st.stop()

# Inteligência artificial
@st.cache_resource
def conectar():
    return genai.Client(
        api_key=st.secrets["GEMINI_API_KEY"]
    )

def gerar_ia(pedido):
    try:
        client = conectar()
        modelo = st.secrets.get(
            "GEMINI_MODEL", "gemini-2.5-flash"
        )
        resposta = client.models.generate_content(
            model=modelo,
            contents=(
                "Você é a PL Vendas AI, especialista "
                "em marketing de afiliados no Brasil. "
                "Responda em português, com estratégias "
                "práticas e orçamento zero. "
                "Não invente preços, tendências, avaliações "
                "ou dados de vendas. Não prometa ganhos. "
                "Identifique publicidade de afiliados. "
                + pedido
            )
        )
        st.markdown(resposta.text or "Sem resposta.")
    except Exception:
        st.error(
            "Não foi possível conectar à IA. "
            "Confira a chave, o modelo e a cota da API."
        )

menu = st.sidebar.radio("MENU", [
    "Painel",
    "Assistente IA",
    "Radar de produtos",
    "Analisar produto",
    "Gerador de roteiros",
    "Criador de anúncios",
    "Hashtags",
    "Calendário de conteúdo",
    "Calculadora de comissão"
])

if menu == "Painel":
    st.header("Painel de controle")
    meta = st.number_input(
        "Meta diária de comissão",
        min_value=0.0, value=50.0
    )
    c1, c2 = st.columns(2)
    c1.metric("Meta diária", f"R$ {meta:.2f}")
    c2.metric("Meta mensal", f"R$ {meta*30:.2f}")
    st.info("Bem-vindo à PL Vendas AI 2.0!")
    st.caption("Metas não representam ganhos garantidos.")

elif menu == "Assistente IA":
    st.header("🧠 Assistente de vendas")
    pergunta = st.text_area("O que deseja saber?")
    if st.button("Perguntar à IA") and pergunta.strip():
        with st.spinner("Analisando..."):
            gerar_ia(pergunta)

elif menu == "Radar de produtos":
    st.header("🔎 Radar de oportunidades")
    nicho = st.selectbox("Categoria", [
        "Todos", "Eletrônicos", "Casa e cozinha",
        "Beleza", "Moda", "Automotivo",
        "Ferramentas", "Pet", "Fitness"
    ])
    st.caption("Sugestões da IA, sem dados ao vivo.")
    if st.button("Buscar oportunidades"):
        with st.spinner("Pesquisando ideias..."):
            gerar_ia(
                f"Sugira 10 produtos do nicho {nicho} "
                "para divulgar como afiliado. "
                "Explique o público, potencial de conteúdo, "
                "riscos e como validar a demanda real."
            )

elif menu == "Analisar produto":
    st.header("📊 Análise de produto")
    produto = st.text_input("Nome do produto")
    preco = st.number_input("Preço", min_value=0.0)
    taxa = st.number_input(
        "Comissão (%)", 0.0, 100.0, 15.0
    )
    detalhes = st.text_area("Características do produto")
    st.metric("Comissão por venda",
              f"R$ {preco*taxa/100:.2f}")
    if st.button("Analisar com IA") and produto.strip():
        gerar_ia(
            f"Analise {produto}, preço R$ {preco}, "
            f"comissão {taxa}%. Detalhes: {detalhes}. "
            "Avalie vantagens, riscos, público e estratégias."
        )

elif menu == "Gerador de roteiros":
    st.header("🎬 Roteiros para vídeos")
    produto = st.text_input("Produto")
    detalhes = st.text_area("Benefícios comprovados")
    plataforma = st.selectbox("Plataforma", [
        "TikTok Shop", "Kwai", "Instagram"
    ])
    duracao = st.selectbox("Duração", [
        "15 segundos", "30 segundos", "60 segundos"
    ])
    estilo = st.selectbox("Estilo", [
        "Sem aparecer", "Demonstração",
        "Apresentação", "Narrado por IA"
    ])
    if st.button("Gerar roteiro") and produto.strip():
        gerar_ia(
            f"Crie 3 roteiros para {produto}, "
            f"benefícios: {detalhes}, "
            f"plataforma {plataforma}, "
            f"duração {duracao}, estilo {estilo}. "
            "Inclua gancho, cenas, narração e CTA."
        )

elif menu == "Criador de anúncios":
    st.header("📢 Criador de anúncios")
    produto = st.text_input("Produto")
    detalhes = st.text_area("Informações reais do produto")
    link = st.text_input("Link de afiliado")
    if st.button("Criar anúncio") and produto.strip():
        gerar_ia(
            f"Crie 5 anúncios orgânicos para {produto}. "
            f"Informações: {detalhes}. Link: {link}. "
            "Inclua título, legenda, CTA e transparência "
            "sobre a comissão de afiliado."
        )

elif menu == "Hashtags":
    st.header("#️⃣ Gerador de hashtags")
    produto = st.text_input("Produto ou nicho")
    plataforma = st.selectbox("Rede social", [
        "TikTok Shop", "Kwai", "Instagram"
    ])
    if st.button("Gerar hashtags") and produto.strip():
        gerar_ia(
            f"Sugira 15 hashtags relevantes para "
            f"{produto} no {plataforma}. "
            "Não afirme que estão em alta sem dados."
        )

elif menu == "Calendário de conteúdo":
    st.header("📅 Planejamento de conteúdo")
    nicho = st.text_input("Nicho ou produto")
    dias = st.selectbox("Período", [7, 15, 30])
    if st.button("Criar calendário") and nicho.strip():
        gerar_ia(
            f"Crie um calendário de {dias} dias "
            f"para divulgar {nicho} como afiliado "
            "no TikTok, Kwai e Instagram. "
            "Inclua tema, roteiro curto e chamada para ação."
        )

elif menu == "Calculadora de comissão":
    st.header("💰 Calculadora")
    preco = st.number_input(
        "Preço do produto", min_value=0.0, value=50.0
    )
    taxa = st.slider("Comissão (%)", 0, 100, 15)
    vendas = st.number_input(
        "Vendas por dia", min_value=0, value=5
    )
    comissao = preco * taxa / 100
    st.metric("Por venda", f"R$ {comissao:.2f}")
    st.metric("Por dia", f"R$ {comissao*vendas:.2f}")
    st.metric("Por semana", f"R$ {comissao*vendas*7:.2f}")
    st.metric("Por mês", f"R$ {comissao*vendas*30:.2f}")
    st.caption("Projeções brutas, antes de custos e estornos.")

if st.sidebar.button("Sair"):
    st.session_state.autorizado = False
    st.rerun()

st.divider()
st.caption("PL Vendas AI | Versão 2.0")
