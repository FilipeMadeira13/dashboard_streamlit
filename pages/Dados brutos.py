import time

import pandas as pd
import streamlit as st

from Dashboard import carregar_dados, url

# =========================
# FUNÇÕES
# =========================


@st.cache_data
def converte_csv(df):
    return df.to_csv(index=False).encode("utf-8")


def mensagem_sucesso():
    sucesso = st.success("Arquivo baixado com sucesso!", icon="✅")
    time.sleep(5)
    sucesso.empty()


# =========================
# CARREGAMENTO DE DADOS
# =========================

dados = carregar_dados(url)
dados["Data da Compra"] = pd.to_datetime(dados["Data da Compra"], format="%d/%m/%Y")


if dados.empty:
    st.stop()


# =========================
# INTERFACE
# =========================

st.title("DADOS BRUTOS")

# =========================
# FILTROS
# =========================

# Colunas
with st.expander("Colunas"):
    colunas = st.multiselect(
        "Selecione as colunas", dados.columns, default=list(dados.columns)
    )

# Sidebar
with st.sidebar.expander("Avaliação da compra"):
    avaliacao = st.slider(
        "Selecione a avaliação da compra",
        dados["Avaliação da compra"].min(),
        dados["Avaliação da compra"].max(),
        (dados["Avaliação da compra"].min(), dados["Avaliação da compra"].max()),
    )

with st.sidebar.expander("Categoria do Produto"):
    categoria = st.multiselect(
        "Selecione a categoria do produto",
        sorted(dados["Categoria do Produto"].unique()),
        sorted(dados["Categoria do Produto"].unique()),
    )

with st.sidebar.expander("Data"):
    filtro_data = st.date_input(
        "Selecione o período",
        (dados["Data da Compra"].min(), dados["Data da Compra"].max()),
    )

if isinstance(filtro_data, tuple) and len(filtro_data) == 2:
    data_inicio, data_fim = filtro_data
else:
    data_inicio = data_fim = filtro_data

with st.sidebar.expander("Estado"):
    local_compra = st.multiselect(
        "Selecione o estado",
        sorted(dados["Local da compra"].unique()),
        sorted(dados["Local da compra"].unique()),
    )

with st.sidebar.expander("Frete da Venda"):
    frete = st.slider(
        "Selecione o frete",
        dados["Frete"].min(),
        dados["Frete"].max(),
        (dados["Frete"].min(), dados["Frete"].max()),
    )

with st.sidebar.expander("Latitude"):
    latitude = st.slider(
        "Selecione a latitude",
        dados["lat"].min(),
        dados["lat"].max(),
        (dados["lat"].min(), dados["lat"].max()),
    )

with st.sidebar.expander("Longitude"):
    longitude = st.slider(
        "Selecione a longitude",
        dados["lon"].min(),
        dados["lon"].max(),
        (dados["lon"].min(), dados["lon"].max()),
    )

with st.sidebar.expander("Preço"):
    preco = st.slider("Selecione o preço", 0, 5000, (0, 5000))

with st.sidebar.expander("Produtos"):
    produtos = st.multiselect(
        "Selecione o produto",
        sorted(dados["Produto"].unique()),
        sorted(dados["Produto"].unique()),
    )

with st.sidebar.expander("Quantidade de parcelas"):
    qtd_parcelas = st.slider(
        "Selecione a quantidade de parcelas",
        dados["Quantidade de parcelas"].min(),
        dados["Quantidade de parcelas"].max(),
        (dados["Quantidade de parcelas"].min(), dados["Quantidade de parcelas"].max()),
    )

with st.sidebar.expander("Tipo de pagamento"):
    tipo_pagamento = st.multiselect(
        "Selecione o tipo de pagamento",
        sorted(dados["Tipo de pagamento"].unique()),
        sorted(dados["Tipo de pagamento"].unique()),
    )

with st.sidebar.expander("Vendedor"):
    vendedor = st.multiselect(
        "Selecione o vendedor",
        sorted(dados["Vendedor"].unique()),
        sorted(dados["Vendedor"].unique()),
    )

# =========================
# FILTRAGEM
# =========================

query = """
@avaliacao[0] <= `Avaliação da compra` <= @avaliacao[1] and \
`Categoria do Produto` in @categoria and \
@filtro_data[0] <= `Data da Compra` <= @filtro_data[1] and \
`Local da compra` in @local_compra and \
@frete[0] <= Frete <= @frete[1] and \
@latitude[0] <= lat <= @latitude[1] and \
@longitude[0] <= lon <= @longitude[1] and \
@preco[0] <= Preço <= @preco[1] and \
Produto in @produtos and \
@qtd_parcelas[0] <= `Quantidade de parcelas` <= @qtd_parcelas[1] and \
`Tipo de pagamento` in @tipo_pagamento and \
Vendedor in @vendedor
"""

dados_filtrados = dados.query(query)
dados_filtrados = dados_filtrados[colunas]


# =========================
# VISUALIZAÇÃO
# =========================

st.dataframe(dados_filtrados)
st.markdown(
    f"Estão sendo exibidas :blue[{dados_filtrados.shape[0]}] linhas e :blue[{dados_filtrados.shape[1]}] colunas."
)

# =========================
# DOWNLOAD
# =========================


st.markdown("#### Nome do arquivo")
coluna1, coluna2 = st.columns(2)

with coluna1:
    nome_arquivo = st.text_input("", label_visibility="collapsed", value="dados")
    if not nome_arquivo.endswith(".csv"):
        nome_arquivo += ".csv"

with coluna2:
    st.download_button(
        "Download CSV",
        data=converte_csv(dados_filtrados),
        file_name=nome_arquivo,
        mime="text/csv",
        on_click=mensagem_sucesso,
    )
