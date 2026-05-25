# -*- coding: utf-8 -*-
"""
Created on Fri Apr 17 00:49:26 2026

@author: emanu
"""


import sqlite3
import pandas as pd
from dash import Dash, html, dcc, Input, Output, State, dash_table, ctx
import dash_bootstrap_components as dbc
from datetime import datetime


conn = sqlite3.connect("records.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product TEXT,
    multiday TEXT,
    shipdate TEXT,
    realpackdate TEXT,
    realpackgr TEXT,
    realgramdate TEXT,
    realgram TEXT,
    labelpackdate TEXT,
    lot TEXT,
    qtyunits TEXT,
    client TEXT,
    gtin TEXT,
    leghart TEXT
)
""")
conn.commit()


app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])


def fetch_data(query, params=()):
    df = pd.read_sql_query(query, conn, params=params)

    # Add delete button column
    if not df.empty:
        df["delete"] = "🗑️ Delete"     #(X) means "stay in the same page
    else:
        df["delete"] = []

    return df.to_dict('records')


app.layout = dbc.Container([
    html.H2("Lady Jane Lab Gramming System", className="text-center my-3"),
    
    

    dbc.Row([
        dbc.Col([
            html.Label("Product (Rosin/Gummies/Vape)"),
            dcc.Input(id='product', placeholder='(R/G/V)', style={"width":"100%"}),
            html.Br(),
            
            html.Label("Multiday (Yes/No)"),
            dcc.Input(id='multiday', placeholder='(Y/N)', style={"width":"100%"}),
            html.Br(),

            html.Label("Shipping Date"),
            dcc.DatePickerSingle(id='shipdate', style={"width":"100%"}),
            html.Br(),
            
            html.Label("Real Packaging Date"),
            dcc.DatePickerSingle(id='realpackdate', style={"width":"100%"}),
            html.Br(),
            
            html.Label("Real Packaging Gramming"),
            dcc.Input(id='realpackgr', placeholder='(gr)', style={"width":"100%"}),
            html.Br(),
            
            html.Label("real_gramming_date"),
            dcc.DatePickerSingle(id='realgramdate', style={"width":"100%"}),
            html.Br(),
            
            html.Label("Real Gramming"),
            dcc.Input(id='realgram', placeholder='gr', style={"width":"100%"}),
            html.Br(),
            
            html.Label("Label Packaging Date"),
            dcc.DatePickerSingle(id='labelpackdate', style={"width":"100%"}),
            html.Br(),
            
            html.Label("Lot"),
            dcc.Input(id='lot', placeholder='lot', style={"width":"100%"}),
            html.Br(),
            
            html.Label("Quantity (Units)"),
            dcc.Input(id='qtyunits', placeholder='qty_units', style={"width":"100%"}),
            html.Br(),
            
            html.Label("Client"),
            dcc.Input(id='client', placeholder='client', style={"width":"100%"}),
            html.Br(),
            
            html.Label("GTIN"),
            dcc.Input(id='gtin', placeholder='gtin', style={"width":"100%"}),
            html.Br(),
            
            html.Label("Legion of Hearth (Yes/No)"),
            dcc.Input(id='leghart', placeholder='(Y/N)', style={"width":"100%"}),
            html.Br(),
            
            html.Br(),
            dbc.Button("Save Entry", id='save_btn', color='success'),
            dbc.Button("Load User", id='load_btn', color='info'),
            dbc.Button("Export CSV", id='export_btn', color='secondary'),
        
        ], width=4, style={ "backgroundColor": "#85BCC7","padding": "20px", "borderRadius": "10px"  }),

        dbc.Col([
            dcc.DatePickerSingle(id='shipdate_picker', placeholder='Ship Date'),
            dbc.Button("Search", id='search_btn'),
            dbc.Button("Show All", id='show_all_btn'),

            dash_table.DataTable(
                id='table',
                columns=[
                    {"name": i, "id": i} for i in [                                             #it has to be name instead of product
                        "id","product","multiday","shipdate", "realpackdate", "realpackgr" ,
                        "realgramdate", "realgram", "labelpackdate","lot","qtyunits","client",
                        "gtin","leghart"
                    ]
                ] + [{"name": "Delete", "id": "delete", "presentation": "markdown"}],      #it has to be name instead of product
                page_size=10,
                editable=True,
            )
        ], width=8, style={"backgroundColor": "#F3EBE2","padding": "20px","borderRadius": "40px"
        })
    ])
], style={"backgroundColor": "#f0f2f5", "minHeight": "100vh"}, fluid=True)

# ---------------- CALLBACKS ----------------


@app.callback(
    Output('table', 'data'),
    Input('show_all_btn', 'n_clicks')
)
def load_all(n):
    return fetch_data("SELECT * FROM records")


@app.callback(
    Output('table', 'data', allow_duplicate=True),
    Input('search_btn', 'n_clicks'),
    State('shipdate_picker', 'date'),
    prevent_initial_call=True
)
def search(n, lid):
    return fetch_data("SELECT * FROM records WHERE shipdate=?", (lid,))


@app.callback(
    Output('product', 'value'),
    Output('multiday', 'value'),
    Output('shipdate', 'date'),
    Output('realpackdate', 'date'),
    Output('realpackgr', 'value'),
    Output('realgramdate', 'date'),
    Output('realgram', 'value'),
    Output('labelpackdate', 'date'),
    Output('lot', 'value'),
    Output('qtyunits', 'value'),
    Output('client', 'value'),
    Output('gtin', 'value'),
    Output('leghart', 'value'),
    Input('load_btn', 'n_clicks'),
    State('shipdate_picker', 'date'),
    prevent_initial_call=True
)
def load_user(n, lid):
    cursor.execute("SELECT product, shipdate FROM records WHERE shipdate_picker=? LIMIT 1", (lid,))
    row = cursor.fetchone()
    if row:
        return row[0], row[1], row[2]
    return "", "", ""

@app.callback(
    Output('table', 'data', allow_duplicate=True),
    Input('save_btn', 'n_clicks'),
    State('product', 'value'),
    State('multiday', 'value'),
    State('shipdate', 'date'),
    State('realpackdate', 'date'),
    State('realpackgr', 'value'),
    State('realgramdate', 'date'),
    State('realgram', 'value'),
    State('labelpackdate', 'date'),
    State('lot', 'value'),
    State('qtyunits', 'value'),
    State('client', 'value'),
    State('gtin', 'value'),
    State('leghart', 'value'),
    prevent_initial_call=True
)
def save( n, product, multiday, shipdate, realpackdate, realpackgr, realgramdate, realgram, 
         labelpackdate, lot, qtyunits, client, gtin, leghart):
    cursor.execute("""
    INSERT INTO records (id, product, multiday, shipdate, realpackdate, realpackgr, realgramdate, realgram, 
             labelpackdate, lot, qtyunits, client, gtin, leghart)
    VALUES (?, ?, ?, ?, ?, ?, ?,?, ?, ?, ?, ?, ?, ?)
    """, ( n, product, multiday, shipdate, realpackdate, realpackgr, realgramdate, realgram, 
             labelpackdate, lot, qtyunits, client, gtin, leghart))
    conn.commit()
    return fetch_data("SELECT * FROM records")


@app.callback(
    Output('table', 'data', allow_duplicate=True),
    Input('table', 'active_cell'),
    State('table', 'data'),
    prevent_initial_call=True
)
def handle_delete(active_cell, table_data):
    if not active_cell:
        return table_data

    if active_cell["column_id"] == "delete":
        row = active_cell["row"]
        record_id = table_data[row]["id"]

        cursor.execute("DELETE FROM records WHERE id=?", (record_id,))
        conn.commit()

        return fetch_data("SELECT * FROM records")

    return table_data

@app.callback(
    Input('export_btn', 'n_clicks')
)
def export(n):
    if n:
        df = pd.read_sql_query("SELECT * FROM records", conn)
        df.to_csv("records_export.csv", index=False)

# ---------------- RUN ----------------
if __name__ == '__main__':
    app.run(debug=True)
    
    
# http://127.0.0.1:8050/