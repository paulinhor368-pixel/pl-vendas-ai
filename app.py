import streamlit as st
from google import genai
import hmac

st.set_page_config(
    page_title="PL Vendas AI 2.1",
    page_icon="🛒",
    layout="wide"
)

st.markdown("""
<style>
.stButton > button {
    width: 100%;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

st.title("🛒 PL VENDAS AI 2.1")
st.caption("TikTok Shop | Kwai | Instagram")

# =========================
# PROTECAO DE ACESSO
# =========================

if "APP_PASSWORD" not in st.secrets:
    st.error("Configure APP_PASSWORD nos Secrets.")
    st.stop()

if not st.session_state.get("autorizado", False):
    senha = st.text_input(
        "Senha de acesso",
        type="password"
    )

    if st.button("Entrar"):
        correta = str(st.secrets["APP_PASSWORD"])

        if hmac.compare_digest(
            senha.encode(),
            correta.encode()
        ):
            st.session_state.autorizado = True
            st.rerun()
        else:
            st.error("Senha incorreta.")

    st.stop()

# =========================
# CONEXAO GEMINI
# =========================

@st.cache_resource
def conectar():
    chave = str(
        st.secrets["GEMINI_API_KEY"]
    ).strip()

    return genai.Client(api_key=chave)


@st.cache_data(ttl=600)
def listar_modelos():
    client = conectar()
    modelos = []

    for modelo in client.models.list():
        acoes = modelo.supported_actions or []
        nome = modelo.name or ""

        if (
            "generateContent" in acoes
            and "gemini" in nome.lower()
            and "flash" in nome.lower()
            and "image" not in nome.lower()
            and "audio" not in nome.lower()
            and "tts" not in nome.lower()
            and "live" not in nome.lower()
        ):
            modelos.append(nome)

    return sorted(set(modelos))


def mostrar_erro(e):
    codigo = getattr(e, "code", None)
    status = getattr(e, "status", None)

    st.error("Falha na conexão com a IA.")

    st.write("Tipo:", type(e).__name__)
    st.write("Código:", codigo or "Indisponível")
    st.write("Status:", status or "Indisponível")

    if codigo == 400:
        st.warning(
            "Confira a chave e os parâmetros da API."
        )

    elif codigo == 401:
        st.warning("Falha de autenticação.")

    elif codigo == 403:
        st.warning(
            "Verifique as permissões da chave."
        )

    elif codigo == 404:
        st.warning("Modelo indisponível.")

    elif codigo == 429:
        st.warning(
            "Cota ou limite de requisições atingido. "
            "Confira sua cota gratuita."
        )

    elif codigo == 503:
        st.warning(
            "Serviço temporariamente indisponível."
        )

    elif isinstance(e, KeyError):
        st.warning(
            "Confira as configurações dos Secrets."
        )


def gerar_ia(pedido):
    try:
        if "GEMINI_API_KEY" not in st.secrets:
            st.error("GEMINI_API_KEY não configurada.")
            return

        client = conectar()
        modelos = listar_modelos()

        if not modelos:
            st.warning(
                "Nenhum modelo Flash compatível encontrado."
            )
            return

        preferido = str(
            st.secrets.get(
                "GEMINI_MODEL",
                "gemini-2.5-flash"
            )
        )

        escolhido = next(
            (
                m for m in modelos
                if m.removeprefix("models/") == preferido
            ),
            modelos[0]
        )

        modelo = st.session_state.get(
            "modelo_escolhido",
            escolhido
        )

        if modelo not in modelos:
            modelo = escolhido

        instrucao = """
Você é a PL Vendas AI.
Especialista em marketing de afiliados no Brasil.

Plataformas:
TikTok Shop, Kwai e Instagram.

Orçamento inicial: R$ 0.

Responda em português.
Forneça estratégias práticas e detalhadas.
Priorize divulgação orgânica.
Não invente preços, tendências ou vendas.
Não prometa ganhos garantidos.
Identifique publicidade de afiliados.
Diferencie sugestões de dados comprovados.
"""

        with st.spinner("Inteligência artificial trabalhando..."):
            resposta = client.models.generate_content(
                model=modelo,
                contents=instrucao + "\n" + pedido
            )

        resultado = resposta.text

        if resultado:
            st.session_state["ultimo_resultado"] = resultado
            st.markdown(resultado)
            st.caption(f"Modelo utilizado: {modelo}")

            st.download_button(
                "Baixar resultado",
                resultado,
                file_name="pl_vendas_resultado.txt"
            )
        else:
            st.warning("A IA não retornou texto.")

    except Exception as e:
        mostrar_erro(e)


# =========================
# MENU PRINCIPAL
# =========================

menu = st.sidebar.radio("MENU", [
    "Painel",
    "Diagnóstico da IA",
    "Assistente IA",
    "Radar de produtos",
    "Analisar produto",
    "Gerador de roteiros",
    "Criador de anúncios",
    "Gerador de hashtags",
    "Calendário de conteúdo",
    "Calculadora de comissão"
])

# =========================
# PAINEL
# =========================

if menu == "Painel":

    st.header("📊 Painel de controle")

    meta = st.number_input(
        "Meta diária de comissão",
        min_value=0.0,
        value=50.0
    )

    c1, c2 = st.columns(2)

    c1.metric(
        "Meta diária",
        f"R$ {meta:.2f}"
    )

    c2.metric(
        "Meta mensal",
        f"R$ {meta * 30:.2f}"
    )

    st.success("PL Vendas AI 2.1 online!")

    st.caption(
        "Metas financeiras não são ganhos garantidos."
    )

    st.write("Plataformas de trabalho:")
    st.write("🎵 TikTok Shop")
    st.write("🎬 Kwai")
    st.write("📸 Instagram")

# =========================
# DIAGNOSTICO
# =========================

elif menu == "Diagnóstico da IA":

    st.header("🔧 Diagnóstico da inteligência artificial")

    if "GEMINI_API_KEY" in st.secrets:
        st.success("Chave de API configurada.")
    else:
        st.error("Chave de API não encontrada.")

    if st.button("Testar conexão"):

        try:
            modelos = listar_modelos()

            if modelos:
                st.success(
                    "API respondeu à consulta de modelos!"
                )

                st.session_state["modelos"] = modelos

                st.write(
                    "Modelos encontrados:",
                    len(modelos)
                )
            else:
                st.warning(
                    "Nenhum modelo Flash compatível."
                )

        except Exception as e:
            mostrar_erro(e)

    modelos = st.session_state.get("modelos", [])

    if modelos:
        modelo = st.selectbox(
            "Selecionar modelo",
            modelos
        )

        st.session_state["modelo_escolhido"] = modelo

        if st.button("Testar resposta da IA"):
            gerar_ia(
                "Responda somente: "
                "PL Vendas AI conectada com sucesso!"
            )

    st.caption(
        "Modelos disponíveis não garantem cota gratuita. "
        "Não ative faturamento para este projeto."
    )

# =========================
# ASSISTENTE IA
# =========================

elif menu == "Assistente IA":

    st.header("🧠 Assistente de vendas")

    pergunta = st.text_area(
        "O que deseja saber?"
    )

    if st.button("Perguntar à IA"):
        if pergunta.strip():
            gerar_ia(pergunta)
        else:
            st.warning("Digite uma pergunta.")

# =========================
# RADAR DE PRODUTOS
# =========================

elif menu == "Radar de produtos":

    st.header("🔎 Radar de oportunidades")

    plataforma = st.selectbox(
        "Plataforma",
        ["TikTok Shop", "Kwai", "Instagram"]
    )

    nicho = st.selectbox(
        "Categoria",
        [
            "Todos",
            "Eletrônicos",
            "Casa e cozinha",
            "Beleza",
            "Moda",
            "Automotivo",
            "Ferramentas",
            "Pet",
            "Fitness"
        ]
    )

    quantidade = st.selectbox(
        "Quantidade de produtos",
        [5, 10, 15, 20]
    )

    st.info(
        "Radar de sugestões. "
        "Não consulta vendas em tempo real."
    )

    if st.button("Buscar oportunidades"):

        gerar_ia(
            f"Sugira {quantidade} produtos "
            f"do nicho {nicho} para {plataforma}. "
            "Informe público-alvo, vantagens, riscos, "
            "ideias de vídeos sem aparecer e como "
            "validar demanda e comissão real."
        )

# =========================
# ANALISADOR DE PRODUTOS
# =========================

elif menu == "Analisar produto":

    st.header("📈 Analisador de produtos")

    produto = st.text_input("Nome do produto")

    preco = st.number_input(
        "Preço em reais",
        min_value=0.0,
        value=50.0
    )

    taxa = st.slider(
        "Comissão (%)",
        0, 100, 15
    )

    detalhes = st.text_area(
        "Características e benefícios reais"
    )

    st.metric(
        "Comissão por venda",
        f"R$ {preco * taxa / 100:.2f}"
    )

    if st.button("Analisar produto"):

        if produto.strip():
            gerar_ia(
                f"Analise o produto {produto}. "
                f"Preço: R$ {preco}. "
                f"Comissão: {taxa}%. "
                f"Detalhes: {detalhes}. "
                "Avalie potencial de divulgação, "
                "público, riscos e estratégias."
            )
        else:
            st.warning("Informe o produto.")

# =========================
# GERADOR DE ROTEIROS
# =========================

elif menu == "Gerador de roteiros":

    st.header("🎬 Gerador de roteiros")

    produto = st.text_input("Produto")

    detalhes = st.text_area(
        "Benefícios comprovados"
    )

    plataforma = st.selectbox(
        "Plataforma",
        ["TikTok Shop", "Kwai", "Instagram"]
    )

    duracao = st.selectbox(
        "Duração",
        ["15 segundos", "30 segundos", "60 segundos"]
    )

    estilo = st.selectbox(
        "Estilo",
        [
            "Sem aparecer",
            "Narração por IA",
            "Demonstração",
            "Apresentação"
        ]
    )

    if st.button("Gerar roteiros"):

        if produto.strip():
            gerar_ia(
                f"Crie 3 roteiros para {produto}. "
                f"Benefícios: {detalhes}. "
                f"Plataforma: {plataforma}. "
                f"Duração: {duracao}. "
                f"Estilo: {estilo}. "
                "Inclua gancho inicial, cenas, "
                "narração, legenda e chamada para ação."
            )
        else:
            st.warning("Informe o produto.")

# =========================
# CRIADOR DE ANUNCIOS
# =========================

elif menu == "Criador de anúncios":

    st.header("📢 Criador de anúncios")

    produto = st.text_input("Produto")

    detalhes = st.text_area(
        "Informações reais do produto"
    )

    link = st.text_input("Link de afiliado")

    if st.button("Criar anúncios"):

        if produto.strip():
            gerar_ia(
                f"Crie 5 anúncios para {produto}. "
                f"Detalhes: {detalhes}. "
                f"Link: {link}. "
                "Inclua títulos, descrições, "
                "legendas, CTA e aviso de afiliado."
            )
        else:
            st.warning("Informe o produto.")

# =========================
# HASHTAGS
# =========================

elif menu == "Gerador de hashtags":

    st.header("#️⃣ Gerador de hashtags")

    nicho = st.text_input("Produto ou nicho")

    plataforma = st.selectbox(
        "Plataforma",
        ["TikTok Shop", "Kwai", "Instagram"]
    )

    if st.button("Gerar hashtags"):

        if nicho.strip():
            gerar_ia(
                f"Sugira 15 hashtags relevantes "
                f"para {nicho} no {plataforma}. "
                "Separe por categoria e intenção "
                "de compra. Não invente popularidade."
            )
        else:
            st.warning("Informe o nicho.")

# =========================
# CALENDARIO
# =========================

elif menu == "Calendário de conteúdo":

    st.header("📅 Calendário de publicações")

    nicho = st.text_input("Produto ou nicho")

    dias = st.selectbox(
        "Quantidade de dias",
        [7, 15, 30]
    )

    if st.button("Criar calendário"):

        if nicho.strip():
            gerar_ia(
                f"Crie um calendário de {dias} dias "
                f"para divulgar {nicho} no TikTok Shop, "
                "Kwai e Instagram. Inclua tema diário, "
                "roteiro, legenda e chamada para ação. "
                "Priorize conteúdo sem investimento."
            )
        else:
            st.warning("Informe o nicho.")

# =========================
# CALCULADORA
# =========================

elif menu == "Calculadora de comissão":

    st.header("💰 Calculadora de comissão")

    preco = st.number_input(
        "Preço do produto",
        min_value=0.0,
        value=50.0
    )

    taxa = st.slider(
        "Comissão (%)",
        0, 100, 15
    )

    vendas = st.number_input(
        "Vendas por dia",
        min_value=0,
        value=5
    )

    comissao = preco * taxa / 100

    st.metric(
        "Comissão por venda",
        f"R$ {comissao:.2f}"
    )

    st.metric(
        "Comissão diária",
        f"R$ {comissao * vendas:.2f}"
    )

    st.metric(
        "Comissão semanal",
        f"R$ {comissao * vendas * 7:.2f}"
    )

    st.metric(
        "Comissão mensal",
        f"R$ {comissao * vendas * 30:.2f}"
    )

    st.caption(
        "Projeções antes de custos e estornos."
    )

# =========================
# SAIR
# =========================

if st.sidebar.button("Sair"):
    st.session_state.clear()
    st.rerun()

st.divider()
st.caption("PL Vendas AI | Versão 2.1")
