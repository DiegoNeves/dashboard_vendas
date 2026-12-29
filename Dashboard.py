import streamlit as st
import requests 
import pandas as pd
import plotly.express as px

def formata_numero(valor, prefixo = ''):
    #pequisar para entender melhor essa estrutura
    for unidade in ['', 'mil']:
        if valor < 1000:
            return f'{prefixo} {valor: .2f} {unidade}'
        valor /= 1000 #se for maior do que 1000
    return f'{prefixo} {valor: .2f} milhões'    


st.title('DASHOBOARD DE  VENDAS :shopping_cart:')

url = 'https://labdados.com/produtos'
regioes = ['Brasil','Centro-Oeste','Nordeste','Norte','Sudeste','Sul']

st.sidebar.title('Filtros')
regiao = st.sidebar.selectbox('Região',regioes)

if regiao == 'Brasil':
    regiao = ''

todos_anos = st.sidebar.checkbox('Dados de todo o período', value = True)
if todos_anos:
    ano = '' #significa que quero todos os anos do período)
else:
    ano = st.sidebar.slider('Ano', 2020, 2023)    

query_string = {'regiao': regiao.lower(), 'ano':ano}
response = requests.get(url,params= query_string) 
dados = pd.DataFrame.from_dict(response.json())
# o método from_dict transforma o json em um dataFrame.
#dessa maneira, estaremos transformando a reqsuição em um json, e depois para um dataFrame.
#a partir de agora já conseguimos representar os dados no aplicativo, bastando escrever a variável "dados"

dados['Data da Compra'] = pd.to_datetime(dados['Data da Compra'], format = '%d/%m/%Y') #converter a coluna para dateTime e pego o formato (format) que está na coluna
#a seguir, construir uma  tabela para armazenar essas iinformações

filtro_vendedores = st.sidebar.multiselect('Vendedores', dados['Vendedor'].unique())
if filtro_vendedores:
    dados = dados[dados["Vendedor"].isin(filtro_vendedores)] #cria uma nova taela filtrada e influirá em todo o código abaixo

## 2 - Tabelas 
### Tabelas de receita 
receitas_estados = dados.groupby('Local da compra')[['Preço']].sum()
receitas_estados = dados.drop_duplicates(subset= 'Local da compra')[['Local da compra','lat', 'lon']].merge(receitas_estados, left_on ='Local da compra', right_index = True).sort_values('Preço',ascending=False) 
# nome das colunas a serem mantidas na tabela ['Local da compra','lat', 'lon']
# para agrupar a tabela (com as colunas ['Local da compra','lat', 'lon']) com a tabela qu tem o "groupby" -> merge com a tabela "receita_estados"
#left_on -> a partir de qual coluna (da sigla do estado 'Local da compra')
#right_index -> local da compra se tornou o indice do dataFrame; coloco "true"
#sort_values -> para ordenar ; ascending = false -> para ordenar do maior para o menor
#removas as informações duplicadas -> .drop_duplicates()
#subset indica o valores únicos que serão mantidos (neste caso, nomes de estados); as
#informações duplicadas serão removidadas com base nessa informação
# com a tabela construída, posso criar os gráficos

receita_mensal = dados.set_index('Data da Compra').groupby(pd.Grouper(freq='M'))['Preço'].sum().reset_index() # esse ultimo comando é para resetar o índice para se transformar em uma coluna
# a tabela com as informações de data
# a partir de agora posso construir uma coluna com a informação mês e outra com a informação ano

receita_mensal['Ano'] = receita_mensal['Data da Compra'].dt.year #coluna para ano
receita_mensal['Mes'] = receita_mensal['Data da Compra'].dt.month_name() #coluna para o nome do mês para cada registro
# agora posso construir um gráfico para isso.

#criar uma tabela de receita por categoria do produto
receita_categorias = dados.groupby('Categoria do Produto')[['Preço']].sum().sort_values('Preço',ascending=False) #ordenar do maior para o menor
#agrupei os dados com base na categoria do produto; seleciona a coluna preço para fazer a soma da receita; ordenar a tabela com base na receita (quanto mais receita mais acima da tabela)

### Tabelas de Quantidade de Vendas
##  Tabelas de Quantidade de Vendas por Estado
#st.write(dados)
vendas_estados = pd.DataFrame(dados.groupby('Local da compra')['Preço'].count())
#st.dataframe(vendas_estados)
vendas_estados = dados.drop_duplicates(subset = 'Local da compra')[['Local da compra', 'lat', 'lon']].merge(vendas_estados, left_on = 'Local da compra', right_index = True).sort_values('Preço', ascending = False)
#vendas_vendedores = pd.DataFrame(dados.groupby('Vendedor')['Preço'].count())
#st.dataframe(vendas_vendedores)

##  Tabelas de Quantidade de Vendas Mensal
vendas_mensal = pd.DataFrame(dados.set_index('Data da Compra').groupby(pd.Grouper(freq = 'M'))['Preço'].count()).reset_index()
vendas_mensal['Ano'] = vendas_mensal['Data da Compra'].dt.year
vendas_mensal['Mes'] = vendas_mensal['Data da Compra'].dt.month_name()


##  Tabelas de Quantidade de Vendas por Categoria de Produtos
vendas_categorias = pd.DataFrame(dados.groupby('Categoria do Produto')['Preço'].count().sort_values(ascending = False))

### Tabelas de Vendedores
vendedores = pd.DataFrame(dados.groupby('Vendedor')['Preço'].agg(['sum','count']))
#st.dataframe(vendedores)
#tabela agrupada por vendedores, utilizando o método de agregação para somar de receita e contar a quantidade de venda

## Gráficos 
fig_mapa_receita = px.scatter_geo(receitas_estados, # a seguir os demais parametros #scatter_geo -> tipo de mapa por pontos
                                  lat = 'lat', #latitude 
                                  lon = 'lon', # longitude
                                  scope = 'south america', #filtro para a região do mapa que quero mostrar
                                  size = 'Preço', # altera o tamanho do circulo do gráfico com base na receita de cada estado
                                  template = 'seaborn', #formato visual do gráfico
                                  hover_name = 'Local da compra', # quando passar o mouse, mostrar o nome do estado e sua lat/long
                                  hover_data = {'lat':False, 'lon': False}, # para remover as informações de lat/long
                                  title = 'Receita por estado') # título do gráfico
# coloca pontos no mapa com base na quantidade de receita 

# pegar as informações daqui e inserir na disposição das colunas abaixo

#gráfico de receita mensal:
fig_receita_mensal = px.line(receita_mensal,
                             x = 'Mes',
                             y = 'Preço',
                             markers= True,
                             range_y = (0, receita_mensal.max()),
                             color = 'Ano',
                             line_dash = 'Ano', #cada linha terá um formato para cada ano 
                             title = 'Receita mensal'  )
fig_receita_mensal.update_layout(yaxis_title = 'Receita')


#criar um gráfico de barras para receita mensal:
fig_receita_estados = px.bar(receitas_estados.head(), #head fará aparecer somente os 5 primeiros estados com maior receita
                             x = 'Local da compra', # nome do Estado
                             y = 'Preço', # o valor da receita de cada estado
                             text_auto = True, #colocará o valor em cima de cada coluna
                             title = 'Top estados (receita)')    
fig_receita_estados.update_layout(yaxis_title = 'Receita')


fig_receita_categorias = px.bar(receita_categorias,
                               text_auto = True,
                               title = 'Receita por categoria')
fig_receita_categorias.update_layout(yaxis_title = 'Receita')

#Grafico de mapa de quantidade de vendas por estados
fig_mapa_vendas = px.scatter_geo(vendas_estados,
                                 lat = 'lat',
                                 lon = 'lon',
                                 scope = 'south america',
                                 template = 'seaborn',
                                 size = 'Preço',
                                 hover_name= 'Local da compra',
                                 hover_data= {'lat': False, 'lon': False},
                                 title = 'Vendas por estado',
                                 )

#Gráfico de quantidade de vendas mensal
fig_vendas_mensal = px.line(vendas_mensal,
                            x='Mes',
                            y='Preço',
                            markers=True,
                            range_y=(0,vendas_mensal.max()),
                            color = 'Ano',
                            title = 'Quantidade de vendas mensal')

fig_vendas_mensal.update_layout(yaxis_title='Quantidade de vendas')

#Gráfico dos 5 estados com maior quantidade de vendas
fig_vendas_estados = px.bar(vendas_estados.head(),
                            x = 'Local da compra',
                            y = 'Preço',
                            text_auto=True,
                            title='Top 5 estados')

fig_vendas_estados.update_layout(yaxis_title='Quantidade de vendas')

#Gráfico da quantidade de vendas por categoria de produto
fig_vendas_categorias = px.bar(vendas_categorias,
                              text_auto = True,
                              title = 'Vendas por categoria')
fig_vendas_categorias.update_layout(showlegend=False, yaxis_title='Quantidade de vendas')
## 1 - Visualização no streamlit

aba1,aba2, aba3 = st.tabs(['Receita','Quantidade de vendas', 'Vendedores'])
with aba1:
    coluna1, coluna2 = st.columns(2)
    #clausula 'with' permite que cada coluna seja acessada e os elementos sejam colocados em cada uma das colunas
    with coluna1:
        st.metric('Receita', formata_numero(dados['Preço'].sum(), 'R$'))
        st.plotly_chart(fig_mapa_receita, key="mapa_receita")
        st.plotly_chart(fig_receita_estados, key="receita_estados")
    with coluna2:
        st.metric('Quantidade de Vendas', formata_numero(dados.shape[0])) #aqui não passa o segundo parâmetro pois o prefixo será vazio
        #quantidade de vendas
    #st.metric('Receita', dados['Preço'].sum()) #pega todos os elementos da coluna preço e soma
    #st.metric('Quantidade de Vendas', dados.shape[0]) #atributo shape dá a quantidade de linhas e de colunas do dataFrame
    # dados.shape[0] pega o primeiro valor dessa tupla, ou seja, a quantidade de linhas
        st.plotly_chart(fig_receita_mensal, key="receita_mensal")
        st.plotly_chart(fig_receita_categorias, key="receita_categorias")

with aba2:
    coluna1, coluna2 = st.columns(2)
    #clausula 'with' permite que cada coluna seja acessada e os elementos sejam colocados em cada uma das colunas
    with coluna1:
        st.metric('Receita', formata_numero(dados['Preço'].sum(), 'R$'))
        st.plotly_chart(fig_mapa_vendas, width='content', key="mapa_vendas")
        st.plotly_chart(fig_vendas_estados, width='content', key="vendas_estados")
        
    with coluna2:
        st.metric('Quantidade de Vendas', formata_numero(dados.shape[0])) #aqui não passa o segundo parâmetro pois o prefixo será vazio
        st.plotly_chart(fig_vendas_mensal, width='content', key="vendas_mensal")
        st.plotly_chart(fig_vendas_categorias, width='content', key="vendas_categorias")
with aba3:
    qtd_vendedores = st.number_input('Quantidade de Vendedores', 2, 10, 5)
    coluna1, coluna2 = st.columns(2)
    #clausula 'with' permite que cada coluna seja acessada e os elementos sejam colocados em cada uma das colunas
    with coluna1:
        st.metric('Receita', formata_numero(dados['Preço'].sum(), 'R$'))
        fig_receita_vendedores = px.bar(vendedores[['sum']].sort_values('sum',ascending = False).head(qtd_vendedores),
                                        x = 'sum',
                                        y = vendedores[['sum']].sort_values('sum',ascending = False).head(qtd_vendedores).index,
                                        text_auto = True,
                                        title = f'Top {qtd_vendedores} vendedores (receita)')
        st.plotly_chart(fig_receita_vendedores)
    with coluna2:
        st.metric('Quantidade de Vendas', formata_numero(dados.shape[0])) #aqui não passa o segundo parâmetro pois o prefixo será vazio
        fig_vendas_vendedores = px.bar(vendedores[['count']].sort_values('count',ascending = False).head(qtd_vendedores),
                                                x = 'count',
                                                y = vendedores[['count']].sort_values('count',ascending = False).head(qtd_vendedores).index,
                                                text_auto = True,
                                                title = f'Top {qtd_vendedores} vendedores (quantidade de vendas)')
        st.plotly_chart(fig_vendas_vendedores)
#st.dataframe(dados)
