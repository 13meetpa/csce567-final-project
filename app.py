import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, dcc, html, Input, Output

# Data
summary_df = pd.read_csv("data/final_dataset.csv")
yearly_df = pd.read_csv("data/electricity_clean_2019_2024.csv")

state_abbrev = {
    "Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR",
    "California": "CA", "Colorado": "CO", "Connecticut": "CT",
    "District Of Columbia": "DC", "Delaware": "DE", "Florida": "FL",
    "Georgia": "GA", "Hawaii": "HI", "Idaho": "ID", "Illinois": "IL",
    "Indiana": "IN", "Iowa": "IA", "Kansas": "KS", "Kentucky": "KY",
    "Louisiana": "LA", "Maine": "ME", "Maryland": "MD", "Massachusetts": "MA",
    "Michigan": "MI", "Minnesota": "MN", "Mississippi": "MS", "Missouri": "MO",
    "Montana": "MT", "Nebraska": "NE", "Nevada": "NV", "New Hampshire": "NH",
    "New Jersey": "NJ", "New Mexico": "NM", "New York": "NY",
    "North Carolina": "NC", "North Dakota": "ND", "Ohio": "OH",
    "Oklahoma": "OK", "Oregon": "OR", "Pennsylvania": "PA",
    "Rhode Island": "RI", "South Carolina": "SC", "South Dakota": "SD",
    "Tennessee": "TN", "Texas": "TX", "Utah": "UT", "Vermont": "VT",
    "Virginia": "VA", "Washington": "WA", "West Virginia": "WV",
    "Wisconsin": "WI", "Wyoming": "WY",
}
summary_df["abbr"] = summary_df["State"].map(state_abbrev)

app = Dash(__name__)
server = app.server
app.title = "Data Centers and Electricity Prices"

years = sorted(yearly_df["Year"].unique())
state_options = [{"label": s, "value": s} for s in sorted(yearly_df["State"].unique())]

# Shared tooltip style 
WARM_HOVERLABEL = dict(
    bgcolor="#f5f1e8",
    font_color="#111111",
    font_size=13,
    bordercolor="#cfc6b8",
    font_family="Helvetica Neue, Arial, sans-serif",
    align="left",
)

PAGE_STYLE = {
    "fontFamily": "'Georgia', 'Times New Roman', serif",
    "background": "#faf9f6",
    "minHeight": "100vh",
    "margin": "0",
    "padding": "0",
    "color": "#111111",
}

CONTAINER_STYLE = {
    "maxWidth": "1600px",
    "margin": "0 auto",
    "display": "grid",
    "gridTemplateColumns": "repeat(12, minmax(0, 1fr))",
    "gap": "0",
    "backgroundColor": "#faf9f6",
}

HERO_STYLE = {
    "gridColumn": "1 / -1",
    "padding": "64px 84px 36px 84px",
    "borderBottom": "1.5px solid #111111",
}

MAP_SECTION_STYLE = {
    "gridColumn": "1 / 9",
    "padding": "40px 36px 48px 84px",
    "borderRight": "1px solid #d9d4cc",
    "borderBottom": "1px solid #d9d4cc",
    "backgroundColor": "#faf9f6",
}

SIDEBAR_STYLE = {
    "gridColumn": "9 / -1",
    "padding": "40px 84px 48px 32px",
    "borderBottom": "1px solid #d9d4cc",
    "backgroundColor": "#f7f4ee",
}

FULL_SECTION_STYLE = {
    "gridColumn": "1 / -1",
    "padding": "44px 84px 50px 84px",
    "borderBottom": "1px solid #d9d4cc",
    "backgroundColor": "#faf9f6",
}

FOOTER_STYLE = {
    "gridColumn": "1 / -1",
    "padding": "24px 84px 40px 84px",
    "backgroundColor": "#faf9f6",
}

LABEL_STYLE = {
    "fontFamily": "'Helvetica Neue', Arial, sans-serif",
    "fontSize": "10px",
    "fontWeight": "700",
    "letterSpacing": "0.16em",
    "textTransform": "uppercase",
    "color": "#6b6b6b",
    "marginBottom": "10px",
    "display": "block",
}

TITLE_STYLE = {
    "margin": "0 0 18px 0",
    "fontSize": "54px",
    "fontWeight": "700",
    "lineHeight": "1.03",
    "letterSpacing": "-0.02em",
    "color": "#111111",
}

SUBTITLE_STYLE = {
    "margin": "0 0 14px 0",
    "fontSize": "20px",
    "lineHeight": "1.75",
    "color": "#2c2c2c",
    "maxWidth": "980px",
}

SECTION_TITLE_STYLE = {
    "margin": "0 0 14px 0",
    "fontSize": "30px",
    "fontWeight": "700",
    "lineHeight": "1.2",
    "color": "#111111",
    "fontFamily": "'Georgia', 'Times New Roman', serif",
}

TAB_STYLE = {
    "padding": "12px 18px",
    "fontWeight": "600",
    "fontSize": "12px",
    "fontFamily": "'Helvetica Neue', Arial, sans-serif",
    "letterSpacing": "0.08em",
    "textTransform": "uppercase",
    "border": "none",
    "borderBottom": "1px solid #d9d4cc",
    "backgroundColor": "#faf9f6",
    "color": "#666666",
}

TAB_SELECTED_STYLE = {
    **TAB_STYLE,
    "color": "#111111",
    "borderBottom": "2px solid #111111",
    "backgroundColor": "#f7f4ee",
}

SOURCE_LINK_STYLE = {
    "color": "#111111",
    "textDecoration": "none",
    "fontWeight": "600",
    "fontSize": "12px",
    "fontFamily": "'Helvetica Neue', Arial, sans-serif",
    "display": "inline-block",
    "marginRight": "14px",
    "marginTop": "6px",
    "borderBottom": "1px solid #999999",
    "paddingBottom": "1px",
}

CONTROL_BOX_STYLE = {
    "backgroundColor": "#f7f4ee",
    "border": "1px solid #e1dbd2",
    "padding": "14px 16px 18px 16px",
}

PANEL_BOX_STYLE = {
    "backgroundColor": "#f5f1e8",
    "border": "1px solid #ddd5ca",
    "padding": "14px 16px",
}

def build_year_price_df(selected_year: int) -> pd.DataFrame:
    year_df = yearly_df[yearly_df["Year"] == selected_year].copy()
    merged = summary_df.merge(year_df[["State", "ResidentialPrice"]], on="State", how="left")
    return merged.rename(columns={"ResidentialPrice": "YearPrice"})

def apply_geo_layout(fig: go.Figure, height: int = 600) -> go.Figure:
    fig.update_geos(
        scope="usa",
        visible=False,
        bgcolor="rgba(0,0,0,0)",
        lonaxis_range=[-130, -65],
        lataxis_range=[22, 52],
    )
    fig.update_layout(
        height=height,
        margin=dict(l=4, r=4, t=4, b=4),
        paper_bgcolor="#faf9f6",
        plot_bgcolor="#faf9f6",
        font=dict(family="Georgia, Times New Roman, serif", color="#111111"),
    )
    return fig

app.layout = html.Div(
    style=PAGE_STYLE,
    children=[
        html.Div(style=CONTAINER_STYLE, children=[

            # HERO
            html.Div(style=HERO_STYLE, children=[
                html.Div(
                    "Energy, AI, and Infrastructure",
                    style={
                        "fontFamily": "'Helvetica Neue', Arial, sans-serif",
                        "fontSize": "11px",
                        "fontWeight": "700",
                        "letterSpacing": "0.18em",
                        "textTransform": "uppercase",
                        "color": "#6b6b6b",
                        "marginBottom": "18px",
                    },
                ),
                html.H1(
                    "Do Data Centers Drive Up Your Electricity Bill?",
                    style=TITLE_STYLE,
                ),
                html.P(
                    "Since ChatGPT launched in November 2022, demand for AI compute has exploded. "
                    "That compute lives in data centers that consume enormous amounts of electricity. "
                    "This dashboard investigates whether states with more data center activity also saw "
                    "larger increases in residential electricity prices between 2019 and 2024.",
                    style=SUBTITLE_STYLE,
                ),
                html.P(
                    "Virginia leads the country in data center concentration, while Texas is expanding quickly. "
                    "The maps and charts below compare electricity price changes, data center growth, and state-level trends "
                    "to examine whether the rise of AI infrastructure may be showing up in household utility costs.",
                    style={
                        **SUBTITLE_STYLE,
                        "fontSize": "17px",
                        "maxWidth": "900px",
                        "color": "#444444",
                    },
                ),
                html.Div(
                    style={
                        "marginTop": "22px",
                        "paddingTop": "16px",
                        "borderTop": "1px solid #d9d4cc",
                    },
                    children=[
                        html.Span(
                            "Data sources",
                            style={
                                "fontFamily": "'Helvetica Neue', Arial, sans-serif",
                                "fontSize": "10px",
                                "fontWeight": "700",
                                "letterSpacing": "0.14em",
                                "textTransform": "uppercase",
                                "color": "#6b6b6b",
                                "marginRight": "14px",
                            },
                        ),
                        html.A(
                            "EIA Electricity Data",
                            href="https://www.eia.gov/electricity/data/state/",
                            target="_blank",
                            style=SOURCE_LINK_STYLE,
                        ),
                        html.A(
                            "Aterio Data Center Census",
                            href="https://www.aterio.io/insights/us-data-centers/by-state",
                            target="_blank",
                            style=SOURCE_LINK_STYLE,
                        ),
                    ],
                ),
            ]),

            # MAP SECTION 
            html.Div(style=MAP_SECTION_STYLE, children=[
                dcc.Tabs(
                    id="map-tabs",
                    value="choropleth",
                    style={
                        "borderTop": "1px solid #d9d4cc",
                        "borderBottom": "none",
                        "marginBottom": "26px",
                    },
                    children=[
                        dcc.Tab(label="Electricity Price Map", value="choropleth",
                                style=TAB_STYLE, selected_style=TAB_SELECTED_STYLE),
                        dcc.Tab(label="Data Center Density Map", value="bubble",
                                style=TAB_STYLE, selected_style=TAB_SELECTED_STYLE),
                        dcc.Tab(label="Combined View", value="combined",
                                style=TAB_STYLE, selected_style=TAB_SELECTED_STYLE),
                    ],
                ),

                # Choropleth tab
                html.Div(id="tab-choropleth", style={"padding": "0"}, children=[
                    html.H2("Electricity Price Change by State, 2019–2024", style=SECTION_TITLE_STYLE),
                    html.P(
                        "This map shows how much residential electricity prices changed across the United States. "
                        "You can switch from percentage change to absolute price by year to compare long-term growth "
                        "with a single-year snapshot.",
                        style={"fontSize": "16px", "lineHeight": "1.7", "color": "#3a3a3a",
                               "margin": "0 0 22px 0", "maxWidth": "900px"},
                    ),
                    html.Div(
                        style={"display": "grid", "gridTemplateColumns": "1fr 1fr",
                               "gap": "22px", "marginBottom": "22px"},
                        children=[
                            html.Div(style=CONTROL_BOX_STYLE, children=[
                                html.Label("Color metric", style=LABEL_STYLE),
                                dcc.Dropdown(
                                    id="choropleth-color-mode",
                                    options=[
                                        {"label": "Percent Change (2019–2024)", "value": "PctChange"},
                                        {"label": "Residential Price by Selected Year", "value": "YearPrice"},
                                    ],
                                    value="PctChange",
                                    clearable=False,
                                ),
                            ]),
                            html.Div(
                                id="choropleth-slider-container",
                                style={"display": "none", **CONTROL_BOX_STYLE},
                                children=[
                                    html.Label("Year", style=LABEL_STYLE),
                                    dcc.Slider(
                                        id="choropleth-year-slider",
                                        min=min(years), max=max(years), step=1, value=max(years),
                                        marks={
                                            int(y): {"label": str(int(y)),
                                                     "style": {"fontWeight": "600", "color": "#444444", "fontSize": "12px"}}
                                            for y in years if int(y) > min(years)
                                        },
                                        tooltip={"placement": "bottom", "always_visible": False},
                                    ),
                                ],
                            ),
                        ],
                    ),
                    dcc.Graph(id="choropleth-graph", style={"height": "620px"}),
                ]),

                # Bubble tab
                html.Div(id="tab-bubble", style={"padding": "0", "display": "none"}, children=[
                    html.H2("Data Center Density Across the U.S.", style=SECTION_TITLE_STYLE),
                    html.P(
                        "Bubble size represents the selected data center measure for each state. "
                        "Use it to compare operational centers, centers under construction, announced sites, total footprint, "
                        "or the growth ratio between active and incoming infrastructure.",
                        style={"fontSize": "16px", "lineHeight": "1.7", "color": "#3a3a3a",
                               "margin": "0 0 22px 0", "maxWidth": "900px"},
                    ),
                    html.Div(
                        style={"display": "grid", "gridTemplateColumns": "1fr 1fr",
                               "gap": "22px", "marginBottom": "22px"},
                        children=[
                            html.Div(style=CONTROL_BOX_STYLE, children=[
                                html.Label("Bubble size metric", style=LABEL_STYLE),
                                dcc.Dropdown(
                                    id="bubble-metric",
                                    options=[
                                        {"label": "Operational", "value": "Operational"},
                                        {"label": "Under Construction", "value": "UnderConstruction"},
                                        {"label": "Announced", "value": "Announced"},
                                        {"label": "Total", "value": "Total"},
                                        {"label": "Growth Ratio", "value": "GrowthRatio"},
                                    ],
                                    value="Total",
                                    clearable=False,
                                ),
                            ]),
                            html.Div(style=CONTROL_BOX_STYLE, children=[
                                html.Label("Bubble scale", style=LABEL_STYLE),
                                dcc.Slider(
                                    id="bubble-scale-slider",
                                    min=20, max=80, step=10, value=50,
                                    marks={v: str(v) for v in [20, 30, 40, 50, 60, 70, 80]},
                                    tooltip={"placement": "bottom", "always_visible": True},
                                ),
                            ]),
                        ],
                    ),
                    dcc.Graph(id="bubble-graph", style={"height": "620px"}),
                ]),

                # Combined tab
                html.Div(id="tab-combined", style={"padding": "0", "display": "none"}, children=[
                    html.H2(
                        "Electricity Prices and Data Center Presence, Combined",
                        style=SECTION_TITLE_STYLE,
                    ),
                    html.P(
                        "This view overlays electricity pricing and data center concentration in one place. "
                        "Color reflects electricity prices, while bubble size represents the selected data center metric. "
                        "Click any state to see its full breakdown.",
                        style={"fontSize": "16px", "lineHeight": "1.7", "color": "#3a3a3a",
                               "margin": "0 0 22px 0", "maxWidth": "900px"},
                    ),
                    html.Div(
                        style={"display": "grid", "gridTemplateColumns": "1fr 1fr 1fr",
                               "gap": "20px", "marginBottom": "22px"},
                        children=[
                            html.Div(style=CONTROL_BOX_STYLE, children=[
                                html.Label("Map color metric", style=LABEL_STYLE),
                                dcc.Dropdown(
                                    id="combined-color-mode",
                                    options=[
                                        {"label": "Percent Change (2019–2024)", "value": "PctChange"},
                                        {"label": "Residential Price by Selected Year", "value": "YearPrice"},
                                    ],
                                    value="PctChange",
                                    clearable=False,
                                ),
                            ]),
                            html.Div(style=CONTROL_BOX_STYLE, children=[
                                html.Label("Bubble size metric", style=LABEL_STYLE),
                                dcc.Dropdown(
                                    id="combined-bubble-metric",
                                    options=[
                                        {"label": "Operational", "value": "Operational"},
                                        {"label": "Under Construction", "value": "UnderConstruction"},
                                        {"label": "Announced", "value": "Announced"},
                                        {"label": "Total", "value": "Total"},
                                        {"label": "Growth Ratio", "value": "GrowthRatio"},
                                    ],
                                    value="Total",
                                    clearable=False,
                                ),
                            ]),
                            html.Div(style=CONTROL_BOX_STYLE, children=[
                                html.Label("Year", style=LABEL_STYLE),
                                html.Div(
                                    id="combined-slider-container",
                                    style={"display": "none"},
                                    children=[
                                        dcc.Slider(
                                            id="combined-year-slider",
                                            min=min(years), max=max(years), step=1, value=max(years),
                                            marks={
                                                int(y): {"label": str(int(y)),
                                                         "style": {"fontWeight": "600", "color": "#444444", "fontSize": "12px"}}
                                                for y in years if int(y) > min(years)
                                            },
                                            tooltip={"placement": "bottom", "always_visible": False},
                                        ),
                                    ],
                                ),
                                html.Div(
                                    id="combined-slider-placeholder",
                                    style={
                                        "color": "#8a8a8a",
                                        "fontSize": "13px",
                                        "paddingTop": "8px",
                                        "fontFamily": "'Helvetica Neue', Arial, sans-serif",
                                    },
                                    children="Select 'Residential Price by Selected Year' to enable",
                                ),
                            ]),
                        ],
                    ),

                    html.Div(
                        style={
                            "borderTop": "1px solid #d9d4cc",
                            "paddingTop": "18px",
                        },
                        children=[
                            dcc.Graph(id="combined-graph", style={"height": "720px", "marginBottom": "22px"}),

                            html.Div(
                                id="combined-state-panel",
                                style={
                                    "padding": "20px 0 0 0",
                                    "borderTop": "1px solid #d9d4cc",
                                    "background": "#faf9f6",
                                    "display": "flex",
                                    "flexDirection": "column",
                                    "gap": "12px",
                                },
                                children=[
                                    html.Div(
                                        style={
                                            "display": "flex",
                                            "flexDirection": "column",
                                            "alignItems": "center",
                                            "justifyContent": "center",
                                            "gap": "10px",
                                            "color": "#7a7a7a",
                                            "textAlign": "center",
                                            "padding": "28px 0",
                                        },
                                        children=[
                                            html.P(
                                                "Click a state bubble on the map to see its details here.",
                                                style={"fontSize": "14px", "margin": "0"},
                                            ),
                                        ],
                                    ),
                                ],
                            ),
                        ],
                    ),
                ]),
            ]),

            # SIDEBAR 
            html.Div(style=SIDEBAR_STYLE, children=[
                html.Div(
                    "Why this matters",
                    style={
                        "fontFamily": "'Helvetica Neue', Arial, sans-serif",
                        "fontSize": "10px",
                        "fontWeight": "700",
                        "letterSpacing": "0.16em",
                        "textTransform": "uppercase",
                        "color": "#6b6b6b",
                        "marginBottom": "14px",
                    },
                ),
                html.H3(
                    "A surge in computing demand has physical consequences.",
                    style={"fontSize": "28px", "lineHeight": "1.25", "margin": "0 0 16px 0",
                           "fontWeight": "700", "color": "#111111"},
                ),
                html.P(
                    "Artificial intelligence runs on infrastructure: server farms, cooling systems, transmission lines, "
                    "and long-term power contracts. As that infrastructure grows, states may face pressure on electricity demand, "
                    "generation capacity, and pricing.",
                    style={"fontSize": "16px", "lineHeight": "1.8", "margin": "0 0 18px 0", "color": "#333333"},
                ),
                html.P(
                    "This article-style dashboard compares where data centers are concentrated, where they are expanding, "
                    "and how household electricity prices changed over the same period.",
                    style={"fontSize": "16px", "lineHeight": "1.8", "margin": "0 0 24px 0", "color": "#333333"},
                ),
                html.Div(
                    style={"borderTop": "1px solid #d9d4cc", "paddingTop": "18px", "marginTop": "10px"},
                    children=[
                        html.Div(
                            "Reading notes",
                            style={
                                "fontFamily": "'Helvetica Neue', Arial, sans-serif",
                                "fontSize": "10px",
                                "fontWeight": "700",
                                "letterSpacing": "0.16em",
                                "textTransform": "uppercase",
                                "color": "#6b6b6b",
                                "marginBottom": "12px",
                            },
                        ),
                        html.Ul(
                            style={"paddingLeft": "18px", "margin": "0", "color": "#333333",
                                   "fontSize": "15px", "lineHeight": "1.8"},
                            children=[
                                html.Li("Use the map tabs to move between price patterns, infrastructure footprint, and the combined view."),
                                html.Li("Bubble size reflects the metric selected in each control panel."),
                                html.Li("The line chart below marks November 2022 as the beginning of the current AI expansion era."),
                            ],
                        ),
                    ],
                ),
            ]),

            # SCATTER 
            html.Div(style=FULL_SECTION_STYLE, children=[
                html.H2(
                    "Scatter Plot: Data Center Presence vs. Electricity Price Change",
                    style=SECTION_TITLE_STYLE,
                ),
                html.P(
                    "This comparison tests whether states with more data center infrastructure also experienced larger increases "
                    "in residential electricity prices from 2019 to 2024. The trendline helps show whether a broader pattern exists.",
                    style={"fontSize": "16px", "lineHeight": "1.7", "color": "#3a3a3a",
                           "margin": "0 0 16px 0", "maxWidth": "900px"},
                ),
                html.Div(style={**CONTROL_BOX_STYLE, "maxWidth": "360px", "marginBottom": "16px"}, children=[
                    html.Label("X-axis metric", style=LABEL_STYLE),
                    dcc.Dropdown(
                        id="scatter-metric",
                        options=[
                            {"label": "Operational", "value": "Operational"},
                            {"label": "Under Construction", "value": "UnderConstruction"},
                            {"label": "Announced", "value": "Announced"},
                            {"label": "Total", "value": "Total"},
                            {"label": "Growth Ratio", "value": "GrowthRatio"},
                        ],
                        value="Total",
                        clearable=False,
                    ),
                ]),
                dcc.Graph(id="scatter-graph", style={"height": "560px"}),
            ]),

            # TIMESERIES
            html.Div(style=FULL_SECTION_STYLE, children=[
                html.H2(
                    "Residential Electricity Price Trends, 2019–2024",
                    style=SECTION_TITLE_STYLE,
                ),
                html.P(
                    "Select states to compare how residential electricity prices changed over time. "
                    "The vertical marker highlights November 2022, when ChatGPT launched and the AI buildout accelerated.",
                    style={"fontSize": "16px", "lineHeight": "1.7", "color": "#3a3a3a",
                           "margin": "0 0 16px 0", "maxWidth": "900px"},
                ),
                html.Div(style={**CONTROL_BOX_STYLE, "marginBottom": "16px"}, children=[
                    html.Label("Select states to compare", style=LABEL_STYLE),
                    dcc.Dropdown(
                        id="state-selector",
                        options=state_options,
                        value=["Virginia", "Texas", "California"],
                        multi=True,
                    ),
                ]),
                dcc.Graph(id="timeseries-graph", style={"height": "560px"}),
            ]),

            # FOOTER 
            html.Div(style=FOOTER_STYLE, children=[
                html.Div(
                    style={"borderTop": "1px solid #d9d4cc", "paddingTop": "18px", "textAlign": "center"},
                    children=[
                        html.P(
                            [
                                "Data sourced from ",
                                html.A("EIA Electricity Data", href="https://www.eia.gov/electricity/data/state/",
                                       target="_blank", style={"color": "#111111", "fontWeight": "600"}),
                                " and ",
                                html.A("Aterio Data Center Census",
                                       href="https://www.aterio.io/insights/us-data-centers/by-state",
                                       target="_blank", style={"color": "#111111", "fontWeight": "600"}),
                                ". Analysis covers 2019–2024 across all 50 states and Washington, D.C.",
                            ],
                            style={"color": "#4a4a4a", "fontSize": "13px", "margin": "0 0 8px 0",
                                   "fontFamily": "'Helvetica Neue', Arial, sans-serif"},
                        ),
                        html.P(
                            "Built with Plotly Dash · CSCE 567",
                            style={"color": "#8a8a8a", "fontSize": "11px", "margin": "0",
                                   "fontFamily": "'Helvetica Neue', Arial, sans-serif",
                                   "letterSpacing": "0.04em"},
                        ),
                    ],
                ),
            ]),
        ])
    ],
)

# Callbacks

@app.callback(
    Output("choropleth-slider-container", "style"),
    Input("choropleth-color-mode", "value"),
)
def toggle_choropleth_slider(color_mode):
    if color_mode == "YearPrice":
        return {"display": "block", **CONTROL_BOX_STYLE}
    return {"display": "none"}


@app.callback(
    Output("combined-slider-container", "style"),
    Output("combined-slider-placeholder", "style"),
    Input("combined-color-mode", "value"),
)
def toggle_combined_slider(color_mode):
    if color_mode == "YearPrice":
        return {"display": "block"}, {"display": "none"}
    return {"display": "none"}, {
        "color": "#8a8a8a",
        "fontSize": "13px",
        "paddingTop": "8px",
        "fontFamily": "'Helvetica Neue', Arial, sans-serif",
    }


@app.callback(
    Output("tab-choropleth", "style"),
    Output("tab-bubble", "style"),
    Output("tab-combined", "style"),
    Input("map-tabs", "value"),
)
def toggle_tabs(active_tab):
    base = {"padding": "0"}
    hidden = {**base, "display": "none"}
    return (
        base if active_tab == "choropleth" else hidden,
        base if active_tab == "bubble" else hidden,
        base if active_tab == "combined" else hidden,
    )


@app.callback(
    Output("choropleth-graph", "figure"),
    Input("choropleth-color-mode", "value"),
    Input("choropleth-year-slider", "value"),
)
def update_choropleth(color_mode, selected_year):
    map_df = build_year_price_df(selected_year)

    if color_mode == "PctChange":
        color_col = "PctChange"
        color_title = "Pct Change (%)"
        map_df["_hover"] = (
            "<b>" + map_df["State"] + "</b><br><br>"
            + "Electricity change: " + map_df["PctChange"].map("{:.2f}%".format) + "<br>"
            + "2019 price: " + map_df["Price2019"].map("{:.2f} ¢/kWh".format) + "<br>"
            + "2024 price: " + map_df["Price2024"].map("{:.2f} ¢/kWh".format)
        )
    else:
        color_col = "YearPrice"
        color_title = f"Price {selected_year} (¢/kWh)"
        if selected_year != min(years):
            map_df["_hover"] = (
                "<b>" + map_df["State"] + "</b><br><br>"
                + f"{selected_year} price: " + map_df["YearPrice"].map("{:.2f} ¢/kWh".format) + "<br>"
                + "2019 price: " + map_df["Price2019"].map("{:.2f} ¢/kWh".format) + "<br>"
                + "Electricity change: " + map_df["PctChange"].map("{:.2f}%".format)
            )
        else:
            map_df["_hover"] = (
                "<b>" + map_df["State"] + "</b><br><br>"
                + "2019 price: " + map_df["YearPrice"].map("{:.2f} ¢/kWh".format) + "<br>"
                + "Electricity change: " + map_df["PctChange"].map("{:.2f}%".format)
            )

    fig = go.Figure(go.Choropleth(
        locations=map_df["abbr"],
        locationmode="USA-states",
        z=map_df[color_col],
        colorscale="YlOrRd",
        customdata=map_df[["_hover"]],
        hovertemplate="%{customdata[0]}<extra></extra>",
        colorbar=dict(title=color_title, thickness=14, len=0.7),
        marker_line_color="#f3eee6",
        marker_line_width=1,
    ))
    apply_geo_layout(fig, height=620)
    fig.update_layout(hoverlabel=WARM_HOVERLABEL)
    return fig


@app.callback(
    Output("bubble-graph", "figure"),
    Input("bubble-metric", "value"),
    Input("bubble-scale-slider", "value"),
)
def update_bubble(bubble_metric, size_max):
    df = summary_df.copy()
    df["_hover"] = (
        "<b>" + df["State"] + "</b><br><br>"
        + "Operational centers: " + df["Operational"].astype(int).astype(str) + "<br>"
        + "Under construction: " + df["UnderConstruction"].astype(int).astype(str) + "<br>"
        + "Announced: " + df["Announced"].astype(int).astype(str) + "<br>"
        + "Total footprint: " + df["Total"].astype(int).astype(str) + "<br>"
        + "Growth ratio: " + df["GrowthRatio"].map("{:.2f}x".format)
    )

    base = go.Choropleth(
        locations=df["abbr"],
        locationmode="USA-states",
        z=[1] * len(df),
        colorscale=[[0, "#f3eee6"], [1, "#f3eee6"]],
        showscale=False,
        hoverinfo="skip",
        marker_line_color="#d7d0c6",
        marker_line_width=0.8,
    )

    bubble_fig = px.scatter_geo(
        df, locations="abbr", locationmode="USA-states", scope="usa",
        size=bubble_metric, size_max=size_max,
        custom_data=["_hover"],
        color_discrete_sequence=["#8c5a2b"],
    )
    bubble_fig.update_traces(
        hovertemplate="%{customdata[0]}<extra></extra>",
        marker_sizemode="area",
        marker_line=dict(width=1.1, color="#2d2015"),
        marker_opacity=0.68,
    )
    bubble_trace = bubble_fig.data[0]

    fig = go.Figure(data=[base, bubble_trace])
    apply_geo_layout(fig, height=620)
    fig.update_layout(
        annotations=[
            dict(
                text=f"Bubble size = {bubble_metric}",
                x=0.01, y=0.02, xref="paper", yref="paper",
                showarrow=False,
                font=dict(size=12, color="#5b5145", family="Helvetica Neue, Arial, sans-serif"),
            ),
            dict(
                text="Growth Ratio = Under Construction ÷ Operational",
                x=0.01, y=-0.04, xref="paper", yref="paper",
                showarrow=False,
                font=dict(size=11, color="#8b8175", family="Helvetica Neue, Arial, sans-serif"),
            ),
        ],
        hoverlabel=WARM_HOVERLABEL,
    )
    return fig


@app.callback(
    Output("combined-graph", "figure"),
    Input("combined-color-mode", "value"),
    Input("combined-bubble-metric", "value"),
    Input("combined-year-slider", "value"),
)
def update_combined(color_mode, bubble_metric, selected_year):
    map_df = build_year_price_df(selected_year)

    if color_mode == "PctChange":
        color_col = "PctChange"
        color_title = "Pct Change (%)"
        price_hover = "2024 price: " + map_df["Price2024"].map("{:.2f} ¢/kWh".format)
    else:
        color_col = "YearPrice"
        color_title = f"Price {selected_year} (¢/kWh)"
        price_hover = f"{selected_year} price: " + map_df["YearPrice"].map("{:.2f} ¢/kWh".format)

    map_df["_hover"] = (
        "<b>" + map_df["State"] + "</b><br><br>"
        + "Electricity change: " + map_df["PctChange"].map("{:.2f}%".format) + "<br>"
        + price_hover + "<br><br>"
        + "Operational centers: " + map_df["Operational"].astype(int).astype(str) + "<br>"
        + "Under construction: " + map_df["UnderConstruction"].astype(int).astype(str) + "<br>"
        + "Announced: " + map_df["Announced"].astype(int).astype(str) + "<br>"
        + "Total footprint: " + map_df["Total"].astype(int).astype(str) + "<br>"
        + "Growth ratio: " + map_df["GrowthRatio"].map("{:.2f}x".format)
    )

    choropleth = go.Choropleth(
        locations=map_df["abbr"],
        locationmode="USA-states",
        z=map_df[color_col],
        colorscale="YlOrRd",
        customdata=map_df[["_hover"]],
        hovertemplate="%{customdata[0]}<extra></extra>",
        colorbar=dict(title=color_title, thickness=14, len=0.65, x=0.92),
        marker_line_color="#f3eee6",
        marker_line_width=1,
    )

    bubble_fig = px.scatter_geo(
        map_df, locations="abbr", locationmode="USA-states",
        scope="usa", size=bubble_metric, size_max=44,
        custom_data=["_hover"],
        color_discrete_sequence=["#8c5a2b"],
    )
    bubble_fig.update_traces(
        hovertemplate="%{customdata[0]}<extra></extra>",
        marker_sizemode="area",
        marker_line=dict(width=1.2, color="#2d2015"),
        marker_opacity=0.68,
    )
    bubble_trace = bubble_fig.data[0]

    fig = go.Figure(data=[choropleth, bubble_trace])
    apply_geo_layout(fig, height=720)
    fig.update_layout(hoverlabel=WARM_HOVERLABEL)
    return fig


@app.callback(
    Output("combined-state-panel", "children"),
    Input("combined-graph", "clickData"),
    Input("combined-year-slider", "value"),
    Input("combined-color-mode", "value"),
)
def update_combined_panel(click_data, selected_year, color_mode):
    empty = html.Div(
        style={
            "display": "flex",
            "flexDirection": "column",
            "alignItems": "center",
            "justifyContent": "center",
            "gap": "10px",
            "color": "#7a7a7a",
            "textAlign": "center",
            "padding": "28px 0",
            "fontFamily": "'Helvetica Neue', Arial, sans-serif",
        },
        children=[
            html.P("Click a state bubble on the map to see its details here.",
                   style={"fontSize": "14px", "margin": "0"}),
        ],
    )

    if not click_data:
        return empty

    point = click_data["points"][0]
    abbr = point.get("location")
    if not abbr:
        return empty

    state_row = summary_df[summary_df["abbr"] == abbr]
    if state_row.empty:
        return empty

    row = state_row.iloc[0]

    year_price_row = yearly_df[
        (yearly_df["State"] == row["State"]) & (yearly_df["Year"] == selected_year)
    ]
    year_price = year_price_row["ResidentialPrice"].iloc[0] if not year_price_row.empty else None

    price_2019_row = yearly_df[
        (yearly_df["State"] == row["State"]) & (yearly_df["Year"] == min(years))
    ]
    price_2019 = price_2019_row["ResidentialPrice"].iloc[0] if not price_2019_row.empty else None

    year_change = None
    year_pct = None
    if year_price is not None and price_2019 is not None and selected_year != min(years):
        year_change = float(year_price) - float(price_2019)
        year_pct = (year_change / float(price_2019)) * 100

    def stat_row(label, value, color="#2d2d2d"):
        return html.Div(style={
            "display": "flex",
            "justifyContent": "space-between",
            "alignItems": "center",
            "padding": "7px 0",
            "borderBottom": "1px solid #e5ddd2",
            "fontFamily": "'Helvetica Neue', Arial, sans-serif",
        }, children=[
            html.Span(label, style={"fontSize": "13px", "color": "#6a6259"}),
            html.Span(value, style={"fontSize": "14px", "fontWeight": "700", "color": color}),
        ])

    pct_val = float(row["PctChange"]) if row["PctChange"] is not None else 0.0
    pct_color = "#b23a2b" if pct_val > 0 else "#2f6b3b"
    pct_arrow = "▲" if pct_val > 0 else "▼"

    elec_rows = [stat_row("2019 price", f"{row['Price2019']:.2f} ¢/kWh")]

    if color_mode == "YearPrice" and year_price is not None and selected_year != min(years):
        yr_change_val = year_change if year_change is not None else 0.0
        yr_pct_val = year_pct if year_pct is not None else 0.0
        yr_arrow = "▲" if yr_change_val > 0 else "▼"
        yr_color = "#b23a2b" if yr_change_val > 0 else "#2f6b3b"
        if selected_year != max(years):
            elec_rows.append(stat_row(f"{selected_year} price", f"{float(year_price):.2f} ¢/kWh"))
            elec_rows.append(html.Div(style={
                "display": "flex",
                "justifyContent": "space-between",
                "alignItems": "center",
                "padding": "7px 0",
                "borderBottom": "1px solid #e5ddd2",
                "fontFamily": "'Helvetica Neue', Arial, sans-serif",
            }, children=[
                html.Span(f"Change 2019–{selected_year}", style={"fontSize": "13px", "color": "#6a6259"}),
                html.Span(f"{yr_arrow} {abs(yr_pct_val):.2f}%",
                          style={"fontSize": "14px", "fontWeight": "700", "color": yr_color}),
            ]))

    elec_rows.append(stat_row("2024 price", f"{row['Price2024']:.2f} ¢/kWh"))
    elec_rows.append(
        html.Div(style={
            "display": "flex",
            "justifyContent": "space-between",
            "alignItems": "center",
            "paddingTop": "10px",
            "fontFamily": "'Helvetica Neue', Arial, sans-serif",
        }, children=[
            html.Span("Total change 2019–2024", style={"fontSize": "13px", "color": "#6a6259"}),
            html.Span(f"{pct_arrow} {abs(pct_val):.2f}%",
                      style={"fontSize": "18px", "fontWeight": "800", "color": pct_color}),
        ])
    )

    # Wide two-column panel layout 
    return [
        html.Div(style={"textAlign": "center", "marginBottom": "10px"}, children=[
            html.H3(row["State"], style={
                "margin": "0",
                "fontSize": "24px",
                "color": "#111111",
                "fontWeight": "800",
            }),
            html.Span(abbr, style={
                "fontSize": "12px",
                "color": "#7a746c",
                "letterSpacing": "0.12em",
                "fontFamily": "'Helvetica Neue', Arial, sans-serif",
                "textTransform": "uppercase",
            }),
        ]),
        html.Div(
            style={
                "display": "grid",
                "gridTemplateColumns": "1fr 1fr",
                "gap": "18px",
                "marginTop": "8px",
            },
            children=[
                html.Div(style=PANEL_BOX_STYLE, children=[
                    html.Span("Electricity Prices", style={
                        "fontWeight": "700",
                        "color": "#111111",
                        "fontSize": "12px",
                        "display": "block",
                        "marginBottom": "8px",
                        "fontFamily": "'Helvetica Neue', Arial, sans-serif",
                        "letterSpacing": "0.08em",
                        "textTransform": "uppercase",
                    }),
                    *elec_rows,
                ]),
                html.Div(style=PANEL_BOX_STYLE, children=[
                    html.Span("Data Centers", style={
                        "fontWeight": "700",
                        "color": "#111111",
                        "fontSize": "12px",
                        "display": "block",
                        "marginBottom": "8px",
                        "fontFamily": "'Helvetica Neue', Arial, sans-serif",
                        "letterSpacing": "0.08em",
                        "textTransform": "uppercase",
                    }),
                    stat_row("Operational", str(int(row["Operational"])), "#2f6b3b"),
                    stat_row("Under Construction", str(int(row["UnderConstruction"])), "#9a5b16"),
                    stat_row("Announced", str(int(row["Announced"])), "#6e3b8f"),
                    stat_row("Total", str(int(row["Total"])), "#111111"),
                    html.Div(style={
                        "display": "flex",
                        "justifyContent": "space-between",
                        "alignItems": "center",
                        "paddingTop": "10px",
                        "fontFamily": "'Helvetica Neue', Arial, sans-serif",
                    }, children=[
                        html.Span("Growth ratio", style={"fontSize": "13px", "color": "#6a6259"}),
                        html.Span(f"{float(row['GrowthRatio']):.2f}x",
                                  style={"fontSize": "18px", "fontWeight": "800", "color": "#6b4f2b"}),
                    ]),
                    html.P("Growth ratio = Under Construction ÷ Operational",
                           style={
                               "fontSize": "11px",
                               "color": "#8d8479",
                               "margin": "8px 0 0 0",
                               "borderTop": "1px solid #e5ddd2",
                               "paddingTop": "7px",
                               "fontFamily": "'Helvetica Neue', Arial, sans-serif",
                           }),
                ]),
            ],
        ),
    ]


@app.callback(
    Output("scatter-graph", "figure"),
    Input("scatter-metric", "value"),
)
def update_scatter(metric):
    df = summary_df.copy()
    df[metric] = pd.to_numeric(df[metric], errors="coerce")
    df["PctChange"] = pd.to_numeric(df["PctChange"], errors="coerce")
    df = df.dropna(subset=[metric, "PctChange"])

    df["_hover"] = (
        "<b>" + df["State"] + " (" + df["abbr"] + ")</b><br><br>"
        + f"{metric}: " + df[metric].map("{:.2f}".format) + "<br>"
        + "Electricity change: " + df["PctChange"].map("{:.2f}%".format) + "<br>"
        + "2019 price: " + df["Price2019"].map("{:.2f} ¢/kWh".format) + "<br>"
        + "2024 price: " + df["Price2024"].map("{:.2f} ¢/kWh".format)
    )

    fig = px.scatter(
        df, x=metric, y="PctChange",
        trendline="ols",
        labels={metric: metric, "PctChange": "Percent Change in Residential Price (%)"},
        color="PctChange",
        color_continuous_scale="YlOrRd",
        custom_data=["_hover"],
    )
    fig.update_traces(
        hovertemplate="%{customdata[0]}<extra></extra>",
        marker=dict(size=11, line=dict(width=0.7, color="#f7f4ee")),
        selector=dict(type="scatter"),
    )
    fig.update_layout(
        height=560,
        margin=dict(l=20, r=20, t=20, b=20),
        paper_bgcolor="#faf9f6",
        plot_bgcolor="#f5f1e8",
        coloraxis_showscale=False,
        font=dict(family="Georgia, Times New Roman, serif", color="#111111"),
        hoverlabel=WARM_HOVERLABEL,
    )
    fig.update_xaxes(gridcolor="#ddd5ca", zeroline=False, linecolor="#c8c0b4")
    fig.update_yaxes(gridcolor="#ddd5ca", zeroline=False, linecolor="#c8c0b4")
    return fig


@app.callback(
    Output("timeseries-graph", "figure"),
    Input("state-selector", "value"),
)
def update_timeseries(selected_states):
    if not selected_states:
        selected_states = ["Virginia", "Texas", "California"]
    filtered = yearly_df[yearly_df["State"].isin(selected_states)].copy()

    fig = px.line(
        filtered, x="Year", y="ResidentialPrice", color="State", markers=True,
        labels={"ResidentialPrice": "Residential Price (cents/kWh)"},
        custom_data=["State"],
    )
    fig.update_traces(
        line=dict(width=2.5),
        marker=dict(size=7),
        hovertemplate="<b>%{customdata[0]}</b><br>Year: %{x}<br>Price: %{y:.2f} ¢/kWh<extra></extra>",
    )
    fig.add_vline(
        x=2022,
        line_dash="dash",
        line_color="#9a5b16",
        line_width=1.8,
        opacity=0.7,
    )
    fig.add_annotation(
        x=2022, y=1.0,
        xref="x", yref="paper",
        text="ChatGPT<br>Nov 2022",
        showarrow=False,
        xanchor="left",
        xshift=6,
        font=dict(size=10, color="#9a5b16"),
        bgcolor="rgba(250,249,246,0.92)",
        bordercolor="#c9b08c",
        borderwidth=1,
        borderpad=4,
    )
    fig.update_layout(
        height=560,
        margin=dict(l=20, r=20, t=20, b=20),
        paper_bgcolor="#faf9f6",
        plot_bgcolor="#f5f1e8",
        legend_title_text="State",
        legend=dict(
            bgcolor="rgba(250,249,246,0.92)",
            bordercolor="#d9d4cc",
            borderwidth=1,
            font=dict(family="Helvetica Neue, Arial, sans-serif", size=12),
        ),
        font=dict(family="Georgia, Times New Roman, serif", color="#111111"),
        hoverlabel=WARM_HOVERLABEL,
    )
    fig.update_xaxes(gridcolor="#ddd5ca", dtick=1, linecolor="#c8c0b4")
    fig.update_yaxes(gridcolor="#ddd5ca", linecolor="#c8c0b4")
    return fig


if __name__ == "__main__":
    app.run(debug=True)