import streamlit as st
from google import genai
import hmac
import re

st.set_page_config(
    page_title="PL Vendas AI 2.2",
    page_icon="🛒",
    layout="wide"
)

st.markdown("""
<style>
.stButton > button {
    width: 100%;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

st.title("🛒 PL VENDAS AI 2.2")
st.caption("TikTok Shop | Kwai | Instagram")

# =========================
# SEGURANCA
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
# CONFIGURACAO GEMINI
# =========================

def obter_chave():
    return str(
        st.secrets.get("GEMINI_API_KEY", "")
    ).strip()


def conectar():
    chave = obter_chave()

    if not chave:
        raise ValueError("Chave de API vazia.")

    return genai.Client(api_key=chave)


# =========================
# DIAGNOSTICO DE ERROS
# =========================

def mostrar_erro(e):

    codigo = getattr(e, "code", None)
    status = getattr(e, "status", None)

    mensagem = str(
        getattr(e, "message", None) or str(e)
    )

    chave = obter_chave()

    if chave:
        mensagem = mensagem.replace(
            chave, "[CHAVE OCULTA]"
        )

    mensagem = re.sub(
        r"AIza[A-Za-z0-9_-]+",
        "[CHAVE OCULTA]",
        mensagem
    )

    mensagem = re.sub(
        r"(?i)(key=|api_key=|x-goog-api-key:)\s*[^&\s]+",
        "[CREDENCIAL OCULTA]",
        mensagem
    )

    st.error("Falha na conexão com Gemini.")

    st.write("Tipo:", type(e).__name__)
    st.write("Código:", codigo or "Indisponível")
    st.write("Status:", status or "Indisponível")

    st.subheader("Detalhes do erro")
    st.text(mensagem)

    texto = mensagem.lower()

    if "api_key_invalid" in texto or \
       "api key not valid" in texto:

        st.warning(
            "O Google informou que a chave "
            "de API não é válida."
        )

    elif "location" in texto or \
         "country" in texto or \
         "region" in texto:

        st.warning(
            "Possível restrição regional. "
            "Verifique a região do servidor."
        )

    elif codigo == 400:
        st.warning(
            "Solicitação rejeitada pelo Google. "
            "Confira os detalhes acima."
        )

    elif codigo == 401:
        st.warning("Falha de autenticação.")

    elif codigo == 403:
        st.warning(
            "Verifique as permissões do projeto."
        )

    elif codigo == 404:
        st.warning(
            "Modelo ou recurso indisponível."
        )

    elif codigo == 429:
        st.warning(
            "Limite de utilização ou cota atingida."
        )

    elif codigo == 503:
        st.warning(
            "Serviço temporariamente indisponível."
        )


# =========================
# LISTAGEM DE MODELOS
# =========================

def listar_modelos():

    modelos = []

    with conectar() as client:

        for modelo in client.models.list():

            nome = modelo.name or ""
            acoes = modelo.supported_actions or []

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


def escolher_modelo():

    modelos = st.session_state.get(
        "modelos", []
    )

    if not modelos:
        modelos = listar_modelos()
        st.session_state["modelos"] = modelos

    if not modelos:
        raise ValueError(
            "Nenhum modelo Flash compatível."
        )

    preferido = str(
        st.secrets.get(
            "GEMINI_MODEL",
            "gemini-2.5-flash"
        )
    )

    preferido = preferido.removeprefix("models/")

    padrao = next(
        (
            m for m in modelos
            if m.removeprefix("models/") == preferido
        ),
        modelos[0]
    )

    escolhido = st.session_state.get(
        "modelo_escolhido",
        padrao
    )

    if escolhido not in modelos:
        escolhido = padrao

    return escolhido


# =========================
# INTELIGENCIA ARTIFICIAL
# =========================

def gerar_ia(pedido):

    try:

        modelo = escolher_modelo()

        instrucao = """
Você é a PL Vendas AI.
Especialista em marketing de afiliados no Brasil.

Plataformas:
TikTok Shop, Kwai e Instagram.

Orçamento inicial: R$ 0.

Responda em português.
Priorize estratégias gratuitas.
Crie respostas práticas e organizadas.
Não invente preços, vendas ou tendências.
Não prometa ganhos garantidos.
Não invente benefícios de produtos.
Identifique publicidade de afiliados.
Diferencie sugestões de dados comprovados.
"""

        with st.spinner("Inteligência artificial trabalhando..."):

            with conectar() as client:

                resposta = client.models.generate_content(
                    model=modelo,
                    contents=instrucao + "\n" + pedido
                )

        resultado = resposta.text

        if resultado:

            st.session_state["ultimo_resultado"] = resultado

            st.success("Resposta gerada com sucesso!")
            st.markdown(resultado)
            st.caption(f"Modelo: {modelo}")

        else:
            st.warning("A IA não retornou texto.")

    except Exception as e:
        mostrar_erro(e)


# =========================
# MENU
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
    "Calculadora de comissão",
    "Último resultado"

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

    st.success("PL Vendas AI 2.2 online!")

    st.write("🎵 TikTok Shop")
    st.write("🎬 Kwai")
    st.write("📸 Instagram")

    st.caption(
        "Metas não representam ganhos garantidos."
    )


# =========================
# DIAGNOSTICO
# =========================

elif menu == "Diagnóstico da IA":

    st.header("🔧 Diagnóstico completo")

    chave = obter_chave()

    if chave:

        st.success("Chave encontrada nos Secrets.")

        st.write(
            "Quantidade de caracteres:",
            len(chave)
        )

        if chave.startswith("AIza"):
            st.success("Prefixo usual identificado.")
        else:
            st.info(
                "A chave possui um prefixo diferente. "
                "Confira no Google AI Studio."
            )

        if any(c.isspace() for c in chave):
            st.warning(
                "A chave contém espaços ou quebras de linha."
            )

        if '"' in chave or "'" in chave:
            st.warning(
                "A chave contém aspas adicionais."
            )

        st.caption(
            "A presença da chave não confirma sua validade."
        )

    else:
        st.error("Chave de API não encontrada.")

    if st.button("Testar conexão"):

        st.session_state.pop("modelos", None)

        try:

            with st.spinner("Consultando o Google..."):
                modelos = listar_modelos()

            st.success("Google respondeu à consulta!")

            st.session_state["modelos"] = modelos

            st.write(
                "Modelos compatíveis:",
                len(modelos)
            )

            if not modelos:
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
        "Não ative faturamento. "
        "Modelos disponíveis não garantem cota gratuita."
    )


# =========================
# ASSISTENTE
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
        "Sugestões da IA, sem dados de vendas ao vivo."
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
                f"Analise {produto}. "
                f"Preço: R$ {preco}. "
                f"Comissão: {taxa}%. "
                f"Detalhes: {detalhes}. "
                "Avalie público, riscos, potencial "
                "de divulgação e estratégias."
            )

        else:
            st.warning("Informe o produto.")


# =========================
# ROTEIROS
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
                "Inclua gancho, cenas, narração, "
                "legenda e chamada para ação."
            )

        else:
            st.warning("Informe o produto.")


# =========================
# ANUNCIOS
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
                "Inclua títulos, descrições, legendas, "
                "CTA e aviso de afiliado."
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
        "Rede social",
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
# ULTIMO RESULTADO
# =========================

elif menu == "Último resultado":

    st.header("📄 Último resultado")

    resultado = st.session_state.get(
        "ultimo_resultado", ""
    )

    if resultado:

        st.markdown(resultado)

        st.download_button(
            "Baixar resultado",
            resultado,
            file_name="pl_vendas_resultado.txt"
        )

    else:
        st.info("Nenhum resultado nesta sessão.")


# =========================
# SAIR
# =========================

if st.sidebar.button("Sair"):
    st.session_state.clear()
    st.rerun()

st.divider()
st.caption("PL Vendas AI | Versão 2.2")
