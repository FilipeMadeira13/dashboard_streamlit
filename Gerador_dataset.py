import os
import random
from datetime import datetime, timedelta

import pandas as pd

# Garante pasta
os.makedirs("data", exist_ok=True)

# Estados + coordenadas
estados = {
    "Acre": (-9.02, -70.81),
    "Alagoas": (-9.71, -35.73),
    "Amapá": (1.41, -51.77),
    "Amazonas": (-3.47, -65.10),
    "Bahia": (-12.96, -38.51),
    "Ceará": (-3.71, -38.54),
    "Distrito Federal": (-15.83, -47.86),
    "Espírito Santo": (-20.31, -40.31),
    "Goiás": (-16.64, -49.31),
    "Maranhão": (-2.55, -44.30),
    "Mato Grosso": (-12.64, -55.42),
    "Mato Grosso do Sul": (-20.51, -54.54),
    "Minas Gerais": (-19.92, -43.94),
    "Pará": (-5.53, -52.29),
    "Paraíba": (-7.06, -35.55),
    "Paraná": (-25.42, -49.27),
    "Pernambuco": (-8.28, -35.07),
    "Piauí": (-5.09, -42.80),
    "Rio de Janeiro": (-22.90, -43.20),
    "Rio Grande do Norte": (-5.81, -35.21),
    "Rio Grande do Sul": (-30.03, -51.23),
    "Rondônia": (-10.83, -63.34),
    "Roraima": (2.82, -60.67),
    "Santa Catarina": (-27.33, -49.44),
    "São Paulo": (-23.55, -46.63),
    "Sergipe": (-10.57, -37.45),
    "Tocantins": (-10.25, -48.25),
}

# Peso por estado (mais realista)
pesos_estados = {
    "São Paulo": 0.30,
    "Rio de Janeiro": 0.15,
    "Minas Gerais": 0.12,
    "Bahia": 0.08,
    "Paraná": 0.07,
    "Rio Grande do Sul": 0.07,
    "Pernambuco": 0.05,
    "Ceará": 0.05,
}

# Produtos por categoria
produtos_por_categoria = {
    "Eletrônicos": ["Smartphone", "Notebook", "Fone de Ouvido", "TV"],
    "Roupas": ["Camiseta", "Calça Jeans", "Jaqueta", "Tênis"],
    "Alimentos": ["Chocolate", "Café", "Arroz", "Pizza"],
    "Móveis": ["Sofá", "Mesa", "Cadeira", "Guarda-roupa"],
    "Livros": ["Romance", "Ficção", "Tecnologia", "Autoajuda"],
    "Esportes": ["Bola", "Bicicleta", "Halter", "Esteira"],
}

# Faixa de preço por categoria
faixa_preco = {
    "Eletrônicos": (1000, 5000),
    "Roupas": (50, 300),
    "Alimentos": (10, 100),
    "Móveis": (500, 3000),
    "Livros": (20, 150),
    "Esportes": (100, 1000),
}

# Frete base por estado
frete_base = {
    "São Paulo": 20,
    "Rio de Janeiro": 25,
    "Minas Gerais": 30,
    "Bahia": 40,
    "Ceará": 45,
    "Amazonas": 60,
}

# 🔥 20+ vendedores com perfis diferentes
vendedores = {
    "TechPrime": 1.2,
    "MegaShop": 1.0,
    "BrasilStore": 0.95,
    "TopVendas": 1.1,
    "CompraCerta": 0.9,
    "EletroMax": 1.15,
    "LojaPopular": 0.85,
    "SuperCompras": 1.05,
    "DigitalMix": 1.1,
    "WebStore": 0.98,
    "FlashShop": 1.08,
    "CompraRápida": 0.92,
    "VarejoPlus": 1.03,
    "ShopOnline": 1.0,
    "MaxCompras": 0.97,
    "EconoStore": 0.88,
    "PrimeMarket": 1.12,
    "ClickStore": 0.96,
    "MegaOfertas": 0.93,
    "GlobalShop": 1.07,
    "UltraStore": 1.15,
    "BrasilDigital": 1.02,
}

# Pagamentos
pagamentos = ["Cartão de Crédito", "Pix", "Boleto"]

# Período
start_date = datetime(2020, 1, 1)
end_date = datetime(2025, 12, 31)
delta = end_date - start_date

dados = []

for _ in range(4000):

    # Estado com peso
    estado = random.choices(
        list(estados.keys()),
        weights=[pesos_estados.get(e, 0.01) for e in estados.keys()],
    )[0]

    lat, lon = estados[estado]

    # Categoria e produto
    categoria = random.choice(list(produtos_por_categoria.keys()))
    produto = random.choice(produtos_por_categoria[categoria])

    # Data
    data = start_date + timedelta(days=random.randint(0, delta.days))

    # Preço base
    preco = random.randint(*faixa_preco[categoria])

    # Vendedor
    vendedor = random.choice(list(vendedores.keys()))
    preco = int(preco * vendedores[vendedor])

    # Sazonalidade
    mes = data.month
    if mes in [11, 12]:
        preco *= random.uniform(1.2, 1.5)
    elif mes == 1:
        preco *= random.uniform(0.8, 0.95)

    preco = round(preco, 2)

    # Frete
    base_frete = frete_base.get(estado, 50)
    frete = round(random.uniform(base_frete, base_frete + 30), 2)

    # Avaliação (mais realista)
    avaliacao = round(min(5, max(1, random.gauss(4.2, 0.5))), 1)

    # Pagamento
    tipo_pagamento = random.choices(pagamentos, weights=[0.6, 0.3, 0.1])[0]

    dados.append(
        {
            "Local da compra": estado,
            "lat": lat,
            "lon": lon,
            "Categoria do Produto": categoria,
            "Produto": produto,
            "Preço": preco,
            "Frete": frete,
            "Vendedor": vendedor,
            "Avaliação da Compra": avaliacao,
            "Tipo de Pagamento": tipo_pagamento,
            "Data da Compra": data.strftime("%d/%m/%Y"),
        }
    )

df = pd.DataFrame(dados)

df.to_csv("data/vendas_backup.csv", index=False)

print("✅ Dataset gerado com sucesso!")
