import streamlit as st
import requests 
import pandas as pd
import time

@st.cache_data #para armazenar o dataframe caso ele não seja modificado, otimizando a aplicação
def convert_csv(df):
    return df.to_csv(index = False).encode('utf-8')

def mensagem_sucesso():
    sucesso = st.success('Arquivo baixado com sucesso!', icon = "✅")
    time.sleep(5) #para que a mensagem suma após 5 seg. Foi necessária a inclusão da biblioteca "time"
    sucesso.empty() # a mensagem some

st.title('DADOS BRUTOS')

url = 'https://labdados.com/produtos'

response = requests.get(url) #requisição via get url
dados = pd.DataFrame.from_dict(response.json()) # conversão dos dados de json para Dataframe
dados['Data da Compra'] = pd.to_datetime(dados['Data da Compra'], format = '%d/%m/%Y') # transformo o formato da coluna "Data da Compra" para datetime

# Primeiro filtro: quais colunas quero manter no dataFrame?
with st.expander('Colunas'): 
    #criarei uma série de multiselects para escolher quais colunas ficarão
    colunas = st.multiselect('Selecione as colunas', list(dados.columns),list(dados.columns)) #filtro com todas as colunas da tabela e com todas as colunas marcadas inicialmente

st.sidebar.title('Filtros')
with st.sidebar.expander('Nome do Produto'):
    #filtragem a partir do nome do produto
    #como posso fazer a filtragem de mais de um produto ao mesmo tempo, utilizarei o multiselect
    produtos = st.multiselect('Selecione os produtos:', dados['Produto'].unique(), dados['Produto'].unique() )

with st.sidebar.expander('Categoria do Produto'):
    categoria = st.multiselect('Selecione a categoria:', dados['Categoria do Produto'].unique(), dados['Categoria do Produto'].unique())

with st.sidebar.expander('Preço do produto'):
    preco = st.slider('Selecione o preço', 0, 5000, (0,5000))

with st.sidebar.expander('Frete'):
    frete = st.slider('Selecione o frete', 0, 250, (0,250))

with st.sidebar.expander('Data da Compra'):
    data_compra = st.date_input('Selecione a data', (dados['Data da Compra'].min(),dados['Data da Compra'].max()))

with st.sidebar.expander('Selecione o vendedor'):
    vendedor = st.multiselect('Selecione o vendedor', dados['Vendedor'].unique(), dados['Vendedor'].unique())

with st.sidebar.expander('Selecione o local da compra'):
    local = st.multiselect('Selecione o local da compra', dados['Local da compra'].unique(), dados['Local da compra'].unique())

with st.sidebar.expander('Avaliação da Compra:'):
    avaliacao = st.slider('Selecione o frete', 1, 5, (1,5))

with st.sidebar.expander('Selecione o tipo de pagamento'):
    pagamento = st.multiselect('Selecione o tipo de pagamento', dados['Tipo de pagamento'].unique(), dados['Tipo de pagamento'].unique())

with st.sidebar.expander('Quantidade de Parcelas'):
    qtd_parcelas = st.slider('Selecione a quantidade de parcelas', 1, 24, (1,24))

query = '''Produto in @produtos and \
    `Categoria do Produto` in @categoria and \
    @preco[0] <= Preço <= @preco[1] and \
    @frete[0] <= Frete <= @frete[1] and \
    @data_compra[0] <= `Data da Compra` <= @data_compra[1] and \
    Vendedor in @vendedor and \
    `Local da compra` in @local and \
    @avaliacao[0] <= `Avaliação da compra` <= @avaliacao[1] and \
    `Tipo de pagamento` in @pagamento and \
    @qtd_parcelas[0] <= `Quantidade de parcelas` <= @qtd_parcelas[1]'''
dados_filtrados = dados.query(query) #filtrar dados  #o texto da query multilinhas deve estar sem espaços após '\' que quebra a linha
dados_filtrados = dados_filtrados[colunas] # filtrar colunas

st.dataframe(dados_filtrados)

st.markdown(f'A tabela possui :blue[{dados_filtrados.shape[0]}] linhas e :blue[{dados_filtrados.shape[1]}] colunas.')

st.markdown("Escreva um nome para o arquivo")
coluna1, coluna2 = st.columns(2)
with coluna1:
    nome_arquivo = st.text_input('', label_visibility='collapsed', value = 'dados')
    # collapsed para que o espaço desse campo seja removido, pois ele está vazio.
    # value é o valor que estará ali por padrão
    nome_arquivo += '.csv' # para concatenar com a extensão, no formato correto.

with coluna2:
    st.download_button( #botão de download
        'Fazer o download da tabela em csv', #label
        data = convert_csv(dados_filtrados), # dados a serem baixados, o dataframe
        file_name=nome_arquivo, #define o nome do arquivo
        mime='text/csv', #formato do arquivo
        on_click=mensagem_sucesso # sempre que o botão for ativado, essa mensagem surgirá
        )
