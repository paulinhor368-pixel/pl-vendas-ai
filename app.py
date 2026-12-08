import streamlit as st

st.set_page_config(
    page_title="PL Vendas AI",
    page_icon="🛒",
    layout="wide"
)

st.title("🛒 PL VENDAS AI 1.0")
st.caption("TikTok Shop | Kwai | Instagram")

menu = st.sidebar.radio("MENU", [
    "Painel",
    "Analisar produto",
    "Gerar conteúdo",
    "Calculadora de comissão"
])

if menu == "Painel":
    st.header("Painel de controle")
    st.metric("Meta diária de comissão", "R$ 50,00")
    st.info("Bem-vindo à PL Vendas AI!")

elif menu == "Analisar produto":
    st.header("Analisador de produtos")
    produto = st.text_input("Nome do produto")
    preco = st.number_input("Preço em R$", min_value=0.0)
    comissao = st.slider("Comissão (%)", 0, 100, 15)
    demanda = st.slider("Demanda percebida", 0, 10, 5)
    concorrencia = st.slider("Concorrência percebida", 0, 10, 5)

    if st.button("Analisar"):
        lucro = preco * comissao / 100
        nota = (demanda + 10 - concorrencia) / 2
        st.write("Produto:", produto)
        st.metric("Comissão por venda", f"R$ {lucro:.2f}")
        st.metric("Nota estimada", f"{nota:.1f}/10")
        st.caption("Nota baseada nos dados informados, não em pesquisa de mercado.")

elif menu == "Gerar conteúdo":
    st.header("Gerador de conteúdo")
    produto = st.text_input("Nome do produto")
    beneficio = st.text_input("Principal benefício comprovado")
    plataforma = st.selectbox("Plataforma", [
        "TikTok Shop", "Kwai", "Instagram"
    ])

    if st.button("Gerar roteiro"):
        if produto and beneficio:
            st.subheader("Roteiro para " + plataforma)
            st.write(f"Conheça {produto}!")
            st.write(f"Principal benefício: {beneficio}.")
            st.write("Confira os detalhes no link de afiliado.")
            st.subheader("Legenda")
            st.write(f"Conheça {produto}. Confira se vale a pena para você! #Publicidade #Achadinhos #Afiliados")
        else:
            st.warning("Preencha os campos.")

elif menu == "Calculadora de comissão":
    st.header("Calculadora de comissão")
    preco = st.number_input("Preço do produto", min_value=0.0, value=50.0)
    taxa = st.slider("Comissão (%)", 0, 100, 15)
    vendas = st.number_input("Vendas por dia", min_value=0, value=5)
    ganho = preco * taxa / 100

    st.metric("Comissão por venda", f"R$ {ganho:.2f}")
    st.metric("Comissão diária", f"R$ {ganho*vendas:.2f}")
    st.metric("Projeção mensal (30 dias)", f"R$ {ganho*vendas*30:.2f}")

st.divider()
st.caption("PL Vendas AI | Versão 1.0")
