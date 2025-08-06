# Importando as bibliotecas necessárias (com os imports atualizados)
import pandas as pd
import dash
from dash import dcc
from dash import html
import plotly.express as px
import dash_bootstrap_components as dbc
from dash.dependencies import Input, Output

# --- Carregando os Dados ---
# Usamos um dataset que já vem com o Plotly. Não precisa de arquivo CSV!
df = px.data.gapminder()

# --- Inicializando o App Dash com um tema do Bootstrap ---
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.LUX])
server = app.server

# --- Layout do Dashboard ---
app.layout = dbc.Container([
    # Linha 1: Título
    dbc.Row([
        dbc.Col(html.H1("Dashboard Socioeconômico Mundial", className="text-center text-primary mb-4"), width=12)
    ]),

    # Linha 2: KPIs (Indicadores Chave)
    dbc.Row([
        dbc.Col(dbc.Card(dbc.CardBody([
            html.H4("Total de Países", className="card-title"),
            html.P(f"{df['country'].nunique()}", className="card-text")
        ])), width=4),
        dbc.Col(dbc.Card(dbc.CardBody([
            html.H4("Continentes Analisados", className="card-title"),
            html.P(f"{df['continent'].nunique()}", className="card-text")
        ])), width=4),
        dbc.Col(dbc.Card(dbc.CardBody([
            html.H4("Período de Tempo", className="card-title"),
            html.P(f"{df['year'].min()} - {df['year'].max()}", className="card-text")
        ])), width=4),
    ], className="mb-4"),

    # Linha 3: Filtros
    dbc.Row([
        dbc.Col([
            html.Label("Filtrar por Continente:"),
            dcc.Dropdown(
                id='continent-filter',
                options=[{'label': continent, 'value': continent} for continent in sorted(df['continent'].unique())],
                value=None,
                placeholder="Selecione um ou mais continentes",
                multi=True
            )
        ], width=12),
    ], className="mb-4"),

    # Linha 4: Gráficos Principais
    dbc.Row([
        # Gráfico de bolhas (a "história" do Gapminder)
        dbc.Col(dcc.Graph(id='lifeexp-vs-gdp'), width=12)
    ], className="mb-4"),

    # Linha 5: Gráficos Secundários
    dbc.Row([
        dbc.Col(dcc.Graph(id='gdp-by-continent'), width=6),
        dbc.Col(dcc.Graph(id='pop-by-continent'), width=6),
    ]),

], fluid=True)


# --- Callbacks para Interatividade ---
@app.callback(
    [Output('lifeexp-vs-gdp', 'figure'),
     Output('gdp-by-continent', 'figure'),
     Output('pop-by-continent', 'figure')],
    [Input('continent-filter', 'value')]
)
def update_graphs(selected_continents):
    # Se nenhum continente for selecionado, usa o dataframe inteiro
    if not selected_continents:
        filtered_df = df
    else:
        filtered_df = df[df['continent'].isin(selected_continents)]

    # 1. Gráfico: Expectativa de Vida vs. PIB per capita
    fig_bubble = px.scatter(
        filtered_df,
        x="gdpPercap",
        y="lifeExp",
        animation_frame="year",
        animation_group="country",
        size="pop",
        color="continent",
        hover_name="country",
        log_x=True,
        size_max=60,
        title="Evolução da Expectativa de Vida vs. PIB per Capita",
        labels={'gdpPercap': 'PIB per Capita (Log)', 'lifeExp': 'Expectativa de Vida', 'pop': 'População'}
    )

    # 2. Gráfico: PIB médio por continente
    gdp_df = filtered_df.groupby('continent')['gdpPercap'].mean().reset_index()
    fig_gdp = px.bar(
        gdp_df,
        x='continent',
        y='gdpPercap',
        color='continent',
        title='PIB per Capita Médio por Continente',
        labels={'continent': 'Continente', 'gdpPercap': 'PIB per Capita Médio'}
    )

    # 3. Gráfico: População total por continente
    pop_df = filtered_df.groupby('continent')['pop'].sum().reset_index()
    fig_pop = px.pie(
        pop_df,
        names='continent',
        values='pop',
        title='População Total por Continente',
        hole=0.3
    )
    fig_pop.update_traces(textinfo='percent+label')

    return fig_bubble, fig_gdp, fig_pop


# --- Executando o servidor (COM A CORREÇÃO) ---
if __name__ == '__main__':
    app.run(debug=True)