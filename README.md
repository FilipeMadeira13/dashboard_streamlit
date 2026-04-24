# Dashboard Streamlit

## Sobre o projeto
Dashboard Streamlit é uma aplicação web interativa desenvolvida com Python e Streamlit para visualizar dados de vendas de forma rápida e intuitiva.

[Link para o aplicativo](https://filipe-madeira-dashboard-vendas.streamlit.app/)

## Estrutura do projeto
- `Dashboard.py` - arquivo principal que executa o dashboard.
- `requirements.txt` - lista de dependências necessárias para rodar o projeto.
- `data/` - pasta com os dados de vendas em CSV.
- `pages/` - página adicional do Streamlit para exibir os dados brutos.

## Funcionalidades
- Visualização de métricas e gráficos com base em dados de vendas.
- Navegação simples entre a interface principal e a página de dados brutos.
- Carregamento de dados via CSV para análise e apresentação.

## Como executar
1. Crie um ambiente virtual:
```bash
python -m venv venv
```
2. Ative o ambiente virtual:
- Windows:
```bash
venv\Scripts\activate
```
- macOS/Linux:
```bash
source venv/bin/activate
```
3. Instale as dependências:
```bash
pip install -r requirements.txt
```
4. Execute o dashboard:
```bash
streamlit run Dashboard.py
```

## Tecnologias
- Python
- Streamlit

## Uso no portfólio
Este projeto demonstra habilidades em:
- desenvolvimento de dashboards interativos;
- análise e visualização de dados;
- criação de aplicações Python para apresentação de resultados.
