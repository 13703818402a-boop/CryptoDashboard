import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import requests
import pandas as pd
from datetime import datetime
import webbrowser
import socket

# ==============================
# 初始化 Dash 应用
# ==============================
app = dash.Dash(__name__)
app.title = "实时加密货币看板"

# 可选币种列表
COINS = {
    "ethereum": "ETH",
    "bitcoin": "BTC",
    "binancecoin": "BNB",
    "cardano": "ADA",
    "solana": "SOL",
    "dogecoin": "DOGE",
}

# 初始化空数据
data = pd.DataFrame(columns=["Time", "Coin", "Price"])

# ==============================
# 页面布局
# ==============================
app.layout = html.Div([
    html.H1("💰 实时加密货币看板", style={"textAlign": "center"}),

    html.Div([
        html.Label("选择币种：", style={"margin-right": "10px"}),
        dcc.Dropdown(
            id="coin-dropdown",
            options=[{"label": f"{COINS[c]} ({c})", "value": c} for c in COINS.keys()],
            value="ethereum",
            clearable=False,
            style={"width": "300px", "display": "inline-block"}
        ),
    ], style={"textAlign": "center", "margin-bottom": "20px"}),

    html.Div(id="coin-card", style={
        "textAlign": "center",
        "margin": "auto",
        "width": "50%",
        "padding": "20px",
        "border": "1px solid #ccc",
        "border-radius": "10px"
    }),

    dcc.Graph(id="price-graph"),

    dcc.Interval(
        id='interval-component',
        interval=10 * 1000,  # 每 10 秒刷新
        n_intervals=0
    )
])

# ==============================
# 获取单个币种实时数据
# ==============================
def get_price(coin):
    url = f"https://api.coingecko.com/api/v3/simple/price?ids={coin}&vs_currencies=usd&include_24hr_change=true"
    response = requests.get(url).json()
    price = response[coin]["usd"]
    change = response[coin]["usd_24h_change"]
    return price, change

# ==============================
# 更新仪表盘
# ==============================
@app.callback(
    [Output("coin-card", "children"),
     Output("price-graph", "figure")],
    [Input("coin-dropdown", "value"),
     Input("interval-component", "n_intervals")]
)
def update_dashboard(selected_coin, n):
    global data

    price, change = get_price(selected_coin)
    now = datetime.now()

    new_row = pd.DataFrame([{"Time": now, "Coin": selected_coin, "Price": price}])
    data = pd.concat([data, new_row], ignore_index=True)
    data_filtered = data[data["Coin"] == selected_coin]

    symbol = COINS[selected_coin]

    # 信息卡片
    card = html.Div([
        html.H2(f"{symbol} / USD"),
        html.P(f"当前价格: ${price:.2f}", style={"font-size": "20px"}),
        html.P(f"24h 涨跌: {change:+.2f}%", 
               style={"color": "green" if change >= 0 else "red", "font-size": "18px"})
    ])

    # 折线图
    fig = {
        "data": [
            {
                "x": data_filtered["Time"],
                "y": data_filtered["Price"],
                "type": "line",
                "name": f"{symbol} 价格"
            }
        ],
        "layout": {
            "title": f"{symbol} 实时价格走势",
            "xaxis": {"title": "时间"},
            "yaxis": {"title": "价格 (USD)"}
        }
    }

    return card, fig

# ==============================
# 主程序入口
# ==============================
if __name__ == "__main__":
    # 自动选择可用端口
    def get_free_port():
        s = socket.socket()
        s.bind(("", 0))
        port = s.getsockname()[1]
        s.close()
        return port

    port = get_free_port()
    webbrowser.open(f"http://127.0.0.1:{port}/")
    app.run(debug=False, port=port)
