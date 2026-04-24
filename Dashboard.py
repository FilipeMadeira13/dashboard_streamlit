import pandas as pd
import plotly.express as px
import requests
import streamlit as st

st.set_page_config(
    layout="wide",
    page_title="Dashboard de Vendas",
    page_icon=":shopping_cart:",
)


# =========================
# FUNÇÕES
# =========================


def formata_numero(valor, prefixo=""):
    if pd.isna(valor):
        return "0"

    for unidade in ["", "mil"]:
        if valor < 1000:
            return f"{prefixo} {valor:.2f}{' ' + unidade if unidade else ''}"
        valor /= 1000

    return f"{prefixo} {valor:.2f} milhões"


@st.cache_data
def carregar_dados(url, params=None):
    try:
        response = requests.get(url, timeout=5, params=params)
        response.raise_for_status()
        st.success("Dados carregados da API 🌐")
        return pd.DataFrame.from_dict(response.json())

    except requests.RequestException:
        st.warning(
            "API fora do ar. Usando dados locais. (Filtros podem não funcionar normalmente!) 💾"
        )
        try:
            return pd.read_csv("data/vendas_backup.csv")
        except FileNotFoundError:
            st.error("Arquivo local não encontrado ❌")
            return pd.DataFrame()


# =========================
# FILTROS
# =========================

url = "https://labdados.com/produtos"
regioes = ["Brasil", "Centro-oeste", "Nordeste", "Norte", "Sudeste", "Sul"]
st.sidebar.title("Filtros")
regiao = st.sidebar.selectbox("Região", regioes)

if regiao == "Brasil":
    regiao = ""

todos_anos = st.sidebar.checkbox("Dados de todo o período", value=True)

if todos_anos:
    ano = ""
else:
    ano = st.sidebar.slider("Ano", 2020, 2023)

query_string = {"regiao": regiao.lower(), "ano": ano}

dados = carregar_dados(url=url, params=query_string)

if dados.empty:
    st.stop()

# =========================
# TRATAMENTO DE DADOS
# =========================

dados.columns = dados.columns.str.strip()

dados["Data da Compra"] = pd.to_datetime(dados["Data da Compra"], format="%d/%m/%Y")

filtro_vendedores = st.sidebar.multiselect(
    "Vendedor", sorted(dados["Vendedor"].unique())
)

if filtro_vendedores:
    dados = dados[dados["Vendedor"].isin(filtro_vendedores)]


# =========================
# TABELAS
# =========================

# Receita por estado
receita_estado = dados.groupby("Local da compra")[["Preço"]].sum()
receita_estado = (
    dados.drop_duplicates(subset="Local da compra")[["Local da compra", "lat", "lon"]]
    .merge(receita_estado, left_on="Local da compra", right_index=True)
    .sort_values("Preço", ascending=False)
)

receita_mensal = (
    dados.set_index("Data da Compra")
    .groupby(pd.Grouper(freq="MS"))["Preço"]
    .sum()
    .reset_index()
    .sort_values("Data da Compra")
)
receita_mensal["Ano"] = receita_mensal["Data da Compra"].dt.year
receita_mensal["Mes"] = receita_mensal["Data da Compra"].dt.month_name()

receita_categoria = (
    dados.groupby("Categoria do Produto")[["Preço"]]
    .sum()
    .sort_values("Preço", ascending=False)
)

# Quantidade
quantidade_estado = (
    dados.groupby("Local da compra").size().reset_index(name="Quantidade de Vendas")
)

quantidade_estado = (
    dados.drop_duplicates(subset="Local da compra")[["Local da compra", "lat", "lon"]]
    .merge(quantidade_estado, on="Local da compra")
    .sort_values("Quantidade de Vendas", ascending=False)
)

quantidade_mensal = (
    dados.set_index("Data da Compra")
    .groupby(pd.Grouper(freq="MS"))
    .size()
    .reset_index(name="Quantidade de Vendas")
    .sort_values("Data da Compra")
)
quantidade_mensal["Ano"] = quantidade_mensal["Data da Compra"].dt.year
quantidade_mensal["Mes"] = quantidade_mensal["Data da Compra"].dt.month_name()

quantidade_categoria = (
    dados.groupby("Categoria do Produto")
    .size()
    .reset_index(name="Quantidade de Vendas")
    .sort_values("Quantidade de Vendas", ascending=False)
)

# Vendedores
vendedores = pd.DataFrame(dados.groupby("Vendedor")["Preço"].agg(["sum", "count"]))

# =========================
# GRÁFICOS
# =========================

# Receita
fig_mapa_receita = px.scatter_geo(
    receita_estado,
    lat="lat",
    lon="lon",
    scope="south america",
    size="Preço",
    hover_data={"lat": False, "lon": False},
    hover_name="Local da compra",
    template="seaborn",
    title="Receita por Estado",
)

fig_receita_mensal = px.line(
    receita_mensal,
    x="Mes",
    y="Preço",
    title="Receita Mensal",
    markers=True,
    range_y=(0, receita_mensal["Preço"].max()),
    color="Ano",
    line_dash="Ano",
)

fig_receita_mensal.update_layout(yaxis_title="Receita")

fig_receita_estados = px.bar(
    receita_estado.head(),
    x="Local da compra",
    y="Preço",
    text_auto=True,
    title="Top Estados (receita)",
)

fig_receita_estados.update_layout(yaxis_title="Receita")

fig_receita_categorias = px.bar(
    receita_categoria, text_auto=True, title="Receita por Categoria"
)

fig_receita_categorias.update_layout(yaxis_title="Receita")

# Quantidade
fig_mapa_quantidade = px.scatter_geo(
    quantidade_estado,
    lat="lat",
    lon="lon",
    scope="south america",
    size="Quantidade de Vendas",
    hover_data={"lat": False, "lon": False},
    hover_name="Local da compra",
    template="seaborn",
    title="Quantidade de Vendas por Estado",
)

fig_quantidade_mensal = px.line(
    quantidade_mensal,
    x="Mes",
    y="Quantidade de Vendas",
    title="Quantidade de Vendas Mensais",
    markers=True,
    range_y=(0, quantidade_mensal["Quantidade de Vendas"].max()),
    color="Ano",
    line_dash="Ano",
)

fig_quantidade_mensal.update_layout(yaxis_title="Quantidade")

fig_quantidade_estados = px.bar(
    quantidade_estado.head(),
    x="Local da compra",
    y="Quantidade de Vendas",
    text_auto=True,
    title="Top Estados (quantidade)",
)

fig_quantidade_estados.update_layout(yaxis_title="Quantidade de Vendas")

fig_quantidade_categorias = px.bar(
    quantidade_categoria,
    x="Categoria do Produto",
    y="Quantidade de Vendas",
    text_auto=True,
    title="Quantidade por Categoria",
)

fig_quantidade_categorias.update_layout(
    yaxis_title="Quantidade de Vendas", showlegend=False
)

# =========================
# DASHBOARD
# =========================


st.title("Dashboard de Performance de Vendas :shopping_cart:")

aba1, aba2, aba3 = st.tabs(["Receita", "Quantidade de Vendas", "Vendedores"])

with aba1:
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Receita", formata_numero(dados["Preço"].sum(), "R$"))
        st.plotly_chart(fig_mapa_receita, width="stretch")
        st.plotly_chart(fig_receita_estados, width="stretch")

    with col2:
        st.metric("Quantidade", formata_numero(dados.shape[0]))
        st.plotly_chart(fig_receita_mensal, width="stretch")
        st.plotly_chart(fig_receita_categorias, width="stretch")

with aba2:
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Receita", formata_numero(dados["Preço"].sum(), "R$"))
        st.plotly_chart(fig_mapa_quantidade, width="stretch")
        st.plotly_chart(fig_quantidade_estados, width="stretch")

    with col2:
        st.metric("Quantidade", formata_numero(dados.shape[0]))
        st.plotly_chart(fig_quantidade_mensal, width="stretch")
        st.plotly_chart(fig_quantidade_categorias, width="stretch")

with aba3:
    qtd_vendedores = st.number_input("Quantidade de Vendedores", 2, 10, 5)

    top_receita = vendedores.sort_values("sum", ascending=False).head(qtd_vendedores)
    top_qtd = vendedores.sort_values("count", ascending=False).head(qtd_vendedores)

    col1, col2 = st.columns(2)
    with col1:
        st.metric("Receita", formata_numero(dados["Preço"].sum(), "R$"))
        fig_receita_vendedores = px.bar(
            top_receita,
            x="sum",
            y=top_receita.index,
            text_auto=True,
            title=f"Top {qtd_vendedores} vendedores (receita)",
        )
        st.plotly_chart(fig_receita_vendedores, width="stretch")

    with col2:
        st.metric("Quantidade", formata_numero(dados.shape[0]))
        fig_vendas_vendedores = px.bar(
            top_qtd,
            x="count",
            y=top_qtd.index,
            text_auto=True,
            title=f"Top {qtd_vendedores} vendedores (vendas)",
        )
        st.plotly_chart(fig_vendas_vendedores, width="stretch")
