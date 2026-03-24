import pandas as pd
import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import plotly.express as px
import io
import base64

# ---------------- DATA ---------------- #
df = pd.read_csv("superstore.csv", encoding='latin-1')
df['Order Date'] = pd.to_datetime(df['Order Date'])

min_date = df['Order Date'].min()
max_date = df['Order Date'].max()

# ---------------- APP ---------------- #
app = dash.Dash(__name__)

# ---------------- STYLE ---------------- #
CARD = {
    'backgroundColor': 'white',
    'padding': '15px',
    'borderRadius': '12px',
    'boxShadow': '0px 2px 10px rgba(0,0,0,0.1)',
    'textAlign': 'center',
    'width': '30%'
}

# ---------------- LAYOUT ---------------- #
app.layout = html.Div(id='main-container', style={
    'backgroundColor': '#f4f6f9',
    'fontFamily': 'Arial',
    'padding': '15px'
}, children=[

    # TITLE
    html.H2("📊 Superstore Analytics Dashboard", style={'textAlign': 'center'}),

    # CONTROLS ROW
    html.Div([

        dcc.DatePickerRange(
            id='date-range',
            start_date=min_date,
            end_date=max_date
        ),

        dcc.Dropdown(
            id='region-filter',
            options=[{'label': i, 'value': i} for i in df['Region'].unique()],
            multi=True,
            placeholder="Region"
        ),

        dcc.Dropdown(
            id='category-filter',
            options=[{'label': i, 'value': i} for i in df['Category'].unique()],
            multi=True,
            placeholder="Category"
        ),

        dcc.Checklist(
            id='theme-toggle',
            options=[{'label': ' Dark Mode', 'value': 'dark'}],
            value=[]
        )

    ], style={'display': 'flex', 'gap': '10px'}),

    html.Br(),

    # KPI
    html.Div(id='kpi-section', style={'display': 'flex', 'justifyContent': 'space-between'}),

    html.Br(),

    # CHARTS
    html.Div([dcc.Graph(id='sales-region')], style={'marginBottom': '10px'}),
    html.Div([dcc.Graph(id='sales-trend')], style={'marginBottom': '10px'}),

    html.Div([
        dcc.Graph(id='profit-category'),
        dcc.Graph(id='sales-segment')
    ], style={'display': 'flex'}),

    html.Br(),

    dcc.Graph(id='top-products'),

    html.Br(),

    # DOWNLOAD BUTTON
    html.Button("Download Data", id='download-btn'),
    dcc.Download(id="download-data")
])

# ---------------- CALLBACK ---------------- #
@app.callback(
    [
        Output('kpi-section', 'children'),
        Output('sales-region', 'figure'),
        Output('sales-trend', 'figure'),
        Output('profit-category', 'figure'),
        Output('sales-segment', 'figure'),
        Output('top-products', 'figure'),
        Output('main-container', 'style'),
    ],
    [
        Input('date-range', 'start_date'),
        Input('date-range', 'end_date'),
        Input('region-filter', 'value'),
        Input('category-filter', 'value'),
        Input('theme-toggle', 'value'),
    ]
)
def update_dashboard(start_date, end_date, region, category, theme):

    dff = df.copy()

    # DATE FILTER
    dff = dff[(dff['Order Date'] >= start_date) & (dff['Order Date'] <= end_date)]

    if region:
        dff = dff[dff['Region'].isin(region)]

    if category:
        dff = dff[dff['Category'].isin(category)]

    # KPI
    sales = round(dff['Sales'].sum(), 2)
    profit = round(dff['Profit'].sum(), 2)
    orders = len(dff)

    kpis = [
        html.Div([html.H4("Sales"), html.H3(f"${sales}")], style=CARD),
        html.Div([html.H4("Profit"), html.H3(f"${profit}")], style=CARD),
        html.Div([html.H4("Orders"), html.H3(orders)], style=CARD)
    ]

    # CHARTS
    fig1 = px.bar(dff, x='Region', y='Sales', color='Region',
                  title="Sales by Region")

    fig2 = px.line(dff.groupby('Order Date')['Sales'].sum().reset_index(),
                   x='Order Date', y='Sales',
                   title="Sales Trend")

    fig3 = px.pie(dff, names='Category', values='Profit',
                  title="Profit by Category")

    fig4 = px.bar(dff, x='Segment', y='Sales', color='Segment',
                  title="Sales by Segment")

    top = dff.groupby('Product Name')['Sales'].sum().nlargest(10).reset_index()

    fig5 = px.bar(top, x='Sales', y='Product Name', orientation='h',
                  title="Top Products")

    # DARK MODE
    if 'dark' in theme:
        bg = '#1e1e1e'
        text = 'white'
    else:
        bg = '#f4f6f9'
        text = 'black'

    style = {
        'backgroundColor': bg,
        'fontFamily': 'Arial',
        'padding': '15px',
        'color': text
    }

    return kpis, fig1, fig2, fig3, fig4, fig5, style


# ---------------- DOWNLOAD ---------------- #
@app.callback(
    Output("download-data", "data"),
    Input("download-btn", "n_clicks"),
    prevent_initial_call=True
)
def download_data(n):
    return dcc.send_data_frame(df.to_excel, "filtered_data.xlsx", index=False)


# ---------------- RUN ---------------- #
if __name__ == '__main__':
    app.run(debug=True)
    server = app.server