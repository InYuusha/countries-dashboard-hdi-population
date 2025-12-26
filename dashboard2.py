# app.py
import dash
from dash import dcc, html, Input, Output
import plotly.express as px
import pandas as pd
import requests
import time
import os
from itertools import product
from multiprocessing import Pool, cpu_count

# Config
os.makedirs("cache", exist_ok=True)
CACHE_FILE = "cache/v1_country_data.csv"
API_KEY = ""  # ⚠️ Move to env var in production!

# Theme
DARK_BG = "#111111"
CARD_BG = "#1e1e1e"
TEXT_COLOR = "#e0e0e0"
PRIMARY_COLOR = "#4e79a7"

# ISO2 to ISO3 mapping
ISO2_TO_ISO3 = {
    'AF': 'AFG', 'AL': 'ALB', 'DZ': 'DZA', 'AS': 'ASM', 'AD': 'AND', 'AO': 'AGO',
    'AI': 'AIA', 'AQ': 'ATA', 'AG': 'ATG', 'AR': 'ARG', 'AM': 'ARM', 'AW': 'ABW',
    'AU': 'AUS', 'AT': 'AUT', 'AZ': 'AZE', 'BS': 'BHS', 'BH': 'BHR', 'BD': 'BGD',
    'BB': 'BRB', 'BY': 'BLR', 'BE': 'BEL', 'BZ': 'BLZ', 'BJ': 'BEN', 'BM': 'BMU',
    'BT': 'BTN', 'BO': 'BOL', 'BA': 'BIH', 'BW': 'BWA', 'BV': 'BVT', 'BR': 'BRA',
    'IO': 'IOT', 'BN': 'BRN', 'BG': 'BGR', 'BF': 'BFA', 'BI': 'BDI', 'KH': 'KHM',
    'CM': 'CMR', 'CA': 'CAN', 'CV': 'CPV', 'KY': 'CYM', 'CF': 'CAF', 'TD': 'TCD',
    'CL': 'CHL', 'CN': 'CHN', 'CX': 'CXR', 'CC': 'CCK', 'CO': 'COL', 'KM': 'COM',
    'CG': 'COG', 'CD': 'COD', 'CK': 'COK', 'CR': 'CRI', 'CI': 'CIV', 'HR': 'HRV',
    'CU': 'CUB', 'CY': 'CYP', 'CZ': 'CZE', 'DK': 'DNK', 'DJ': 'DJI', 'DM': 'DMA',
    'DO': 'DOM', 'EC': 'ECU', 'EG': 'EGY', 'SV': 'SLV', 'GQ': 'GNQ', 'ER': 'ERI',
    'EE': 'EST', 'ET': 'ETH', 'FK': 'FLK', 'FO': 'FRO', 'FJ': 'FJI', 'FI': 'FIN',
    'FR': 'FRA', 'GF': 'GUF', 'PF': 'PYF', 'TF': 'ATF', 'GA': 'GAB', 'GM': 'GMB',
    'GE': 'GEO', 'DE': 'DEU', 'GH': 'GHA', 'GI': 'GIB', 'GR': 'GRC', 'GL': 'GRL',
    'GD': 'GRD', 'GP': 'GLP', 'GU': 'GUM', 'GT': 'GTM', 'GN': 'GIN', 'GW': 'GNB',
    'GY': 'GUY', 'HT': 'HTI', 'HM': 'HMD', 'VA': 'VAT', 'HN': 'HND', 'HK': 'HKG',
    'HU': 'HUN', 'IS': 'ISL', 'IN': 'IND', 'ID': 'IDN', 'IR': 'IRN', 'IQ': 'IRQ',
    'IE': 'IRL', 'IL': 'ISR', 'IT': 'ITA', 'JM': 'JAM', 'JP': 'JPN', 'JO': 'JOR',
    'KZ': 'KAZ', 'KE': 'KEN', 'KI': 'KIR', 'KP': 'PRK', 'KR': 'KOR', 'KW': 'KWT',
    'KG': 'KGZ', 'LA': 'LAO', 'LV': 'LVA', 'LB': 'LBN', 'LS': 'LSO', 'LR': 'LBR',
    'LY': 'LBY', 'LI': 'LIE', 'LT': 'LTU', 'LU': 'LUX', 'MO': 'MAC', 'MK': 'MKD',
    'MG': 'MDG', 'MW': 'MWI', 'MY': 'MYS', 'MV': 'MDV', 'ML': 'MLI', 'MT': 'MLT',
    'MH': 'MHL', 'MQ': 'MTQ', 'MR': 'MRT', 'MU': 'MUS', 'YT': 'MYT', 'MX': 'MEX',
    'FM': 'FSM', 'MD': 'MDA', 'MC': 'MCO', 'MN': 'MNG', 'ME': 'MNE', 'MS': 'MSR',
    'MA': 'MAR', 'MZ': 'MOZ', 'MM': 'MMR', 'NA': 'NAM', 'NR': 'NRU', 'NP': 'NPL',
    'NL': 'NLD', 'NC': 'NCL', 'NZ': 'NZL', 'NI': 'NIC', 'NE': 'NER', 'NG': 'NGA',
    'NU': 'NIU', 'NF': 'NFK', 'MP': 'MNP', 'NO': 'NOR', 'OM': 'OMN', 'PK': 'PAK',
    'PW': 'PLW', 'PS': 'PSE', 'PA': 'PAN', 'PG': 'PNG', 'PY': 'PRY', 'PE': 'PER',
    'PH': 'PHL', 'PN': 'PCN', 'PL': 'POL', 'PT': 'PRT', 'PR': 'PRI', 'QA': 'QAT',
    'RO': 'ROU', 'RU': 'RUS', 'RW': 'RWA', 'RE': 'REU', 'BL': 'BLM', 'SH': 'SHN',
    'KN': 'KNA', 'LC': 'LCA', 'MF': 'MAF', 'PM': 'SPM', 'VC': 'VCT', 'WS': 'WSM',
    'SM': 'SMR', 'ST': 'STP', 'SA': 'SAU', 'SN': 'SEN', 'RS': 'SRB', 'SC': 'SYC',
    'SL': 'SLE', 'SG': 'SGP', 'SK': 'SVK', 'SI': 'SVN', 'SB': 'SLB', 'SO': 'SOM',
    'ZA': 'ZAF', 'GS': 'SGS', 'SS': 'SSD', 'ES': 'ESP', 'LK': 'LKA', 'SD': 'SDN',
    'SR': 'SUR', 'SJ': 'SJM', 'SZ': 'SWZ', 'SE': 'SWE', 'CH': 'CHE', 'SY': 'SYR',
    'TW': 'TWN', 'TJ': 'TJK', 'TZ': 'TZA', 'TH': 'THA', 'TL': 'TLS', 'TG': 'TGO',
    'TK': 'TKL', 'TO': 'TON', 'TT': 'TTO', 'TN': 'TUN', 'TR': 'TUR', 'TM': 'TKM',
    'TC': 'TCA', 'TV': 'TUV', 'UG': 'UGA', 'UA': 'UKR', 'AE': 'ARE', 'GB': 'GBR',
    'US': 'USA', 'UM': 'UMI', 'UY': 'URY', 'UZ': 'UZB', 'VU': 'VUT', 'VE': 'VEN',
    'VN': 'VNM', 'VG': 'VGB', 'VI': 'VIR', 'WF': 'WLF', 'EH': 'ESH', 'YE': 'YEM',
    'ZM': 'ZMB', 'ZW': 'ZWE'
}

# --- API FETCHING FUNCTIONS (must only be called inside __main__) ---

# def fetch_hdi_data():
#     print("🌍 Fetching HDI data from UNDP API...")
#     try:
#         countries_url = f"https://hdrdata.org/api/Metadata/Countries?apikey={API_KEY}"
#         countries_resp = requests.get(countries_url, timeout=10)
#         countries_resp.raise_for_status()
#         countries = countries_resp.json()
#         iso3_list = [c['code'] for c in countries if len(c['code']) == 3 and c['code'].isalpha()]
        
#         hdi_url = f"https://hdrdata.org/api/CompositeIndices/query?apikey={API_KEY}&indicator=hdi&year=2022&countryOrAggregation={','.join(iso3_list)}"
#         hdi_resp = requests.get(hdi_url, timeout=20)
#         hdi_data = hdi_resp.json()
        
#         records = []
#         for item in hdi_data:
#             if item['indicator'] == 'hdi - Human Development Index (value)' and item['year'] == '2022' and item['value']:
#                 country_full = item['country']
#                 if ' - ' in country_full:
#                     iso3 = country_full.split(' - ')[0]
#                     country_name = country_full.split(' - ', 1)[1]
#                 else:
#                     iso3 = country_full
#                     country_name = country_full
#                 try:
#                     hdi_val = float(item['value'])
#                     records.append({'iso3': iso3, 'country': country_name, 'hdi': hdi_val})
#                 except (ValueError, TypeError):
#                     continue    
#         return pd.DataFrame(records)
#     except Exception as e:
#         print(f"⚠️ HDI fetch failed: {e}")
#         return pd.DataFrame()

# --- Module-level worker function (MUST be top-level for pickling) ---
def _fetch_hdi_chunk_worker(args):
    """Worker function for HDI chunk fetching. Must be top-level."""
    iso3_chunk, api_key = args
    try:
        chunk_str = ','.join(iso3_chunk)
        url = f"https://hdrdata.org/api/CompositeIndices/query?apikey={api_key}&indicator=hdi&year=2022&countryOrAggregation={chunk_str}"
        resp = requests.get(url, timeout=20)
        resp.raise_for_status()
        data = resp.json()
        records = []
        for item in data:
            if (
                item.get('indicator') == 'hdi - Human Development Index (value)'
                and item.get('year') == '2022'
                and item.get('value') is not None
            ):
                country_full = item['country']
                if ' - ' in country_full:
                    iso3 = country_full.split(' - ')[0]
                    country_name = country_full.split(' - ', 1)[1]
                else:
                    iso3 = country_full
                    country_name = country_full
                try:
                    hdi_val = float(item['value'])
                    records.append({'iso3': iso3, 'country': country_name, 'hdi': hdi_val})
                except (ValueError, TypeError):
                    continue
        return records
    except Exception as e:
        print(f"⚠️ HDI chunk error: {e}")
        return []

def fetch_hdi_data():
    """Fetch HDI 2022 using 3 parallel processes."""
    print("🌍 Fetching HDI country list from UNDP API...")
    try:
        countries_url = f"https://hdrdata.org/api/Metadata/Countries?apikey={API_KEY}"
        countries_resp = requests.get(countries_url, timeout=10)
        countries_resp.raise_for_status()
        countries = countries_resp.json()
        iso3_list = [c['code'] for c in countries if len(c['code']) == 3 and c['code'].isalpha()]
        print(f"✅ Found {len(iso3_list)} countries (ISO3).")

        def chunk_list(lst, n):
            k, m = divmod(len(lst), n)
            return [lst[i * k + min(i, m):(i + 1) * k + min(i + 1, m)] for i in range(n)]

        chunks = chunk_list(iso3_list, 3)
        print(f"ParallelGroup: Split into {len(chunks)} chunks ({[len(c) for c in chunks]} countries each).")

        # Prepare arguments: each item is (chunk, API_KEY)
        tasks = [(chunk, API_KEY) for chunk in chunks]

        with Pool(processes=3) as pool:
            results = pool.map(_fetch_hdi_chunk_worker, tasks)

        all_records = [record for sublist in results for record in sublist]
        print(f"✅ HDI data fetched for {len(all_records)} countries.")
        return pd.DataFrame(all_records)

    except Exception as e:
        print(f" HDI data fetch failed: {e}")
        return pd.DataFrame()


def fetch_indicator_data(args):
    iso2, ind_key, ind_code = args
    url = f"http://api.worldbank.org/v2/country/{iso2}/indicator/{ind_code}?format=json&date=2020:2023&per_page=10000"
    try:
        res = requests.get(url, timeout=15)
        if res.status_code == 200:
            data = res.json()
            if len(data) > 1:
                for entry in data[1]:
                    if entry["value"] is not None:
                        return {"iso2": iso2, "indicator": ind_key, "value": entry["value"]}
    except Exception:
        pass
    return None

def fetch_world_bank_data_efficient():
    print("🌐 Fetching World Bank data (multiprocessing)...")
    countries_url = "http://api.worldbank.org/v2/country?format=json&per_page=300"
    countries = requests.get(countries_url, timeout=10).json()[1]

    country_info = {}
    for c in countries:
        if c['region']['id'] == 'NA' or c['id'] in ['TWN', 'SSD']:
            continue
        iso2 = c['iso2Code']
        iso3 = ISO2_TO_ISO3.get(iso2)
        if iso3:
            country_info[iso2] = {'country': c['name'], 'iso3': iso3}

    indicators = {
        'population': 'SP.POP.TOTL',
        'literacy': 'SE.ADT.LITR.ZS',
        'gdp_per_capita': 'NY.GDP.PCAP.CD',
        'gdp_nominal': 'NY.GDP.MKTP.CD',
        'gdp_ppp': 'NY.GDP.MKTP.PP.CD'
    }

    tasks = [(iso2, key, code) for iso2, (key, code) in product(country_info.keys(), indicators.items())]

    all_data = {}
    total = len(tasks)
    completed = 0
    start = time.time()

    with Pool(processes=min(cpu_count(), 3)) as pool:
        for result in pool.imap_unordered(fetch_indicator_data, tasks):
            completed += 1
            if completed % 50 == 0 or completed == total:
                pct = (completed / total) * 100
                print(f"📊 {completed}/{total} ({pct:.1f}%)")
            if result:
                iso2 = result['iso2']
                if iso2 not in all_data:
                    all_data[iso2] = {}
                all_data[iso2][result['indicator']] = result['value']

    rows = []
    for iso2, info in country_info.items():
        if iso2 in all_data:
            row = {'country': info['country'], 'iso3': info['iso3']}
            row.update(all_data[iso2])
            rows.append(row)

    print(f"✅ World Bank download complete in {time.time() - start:.1f}s")
    return pd.DataFrame(rows)

def fetch_or_load_data():
    if os.path.exists(CACHE_FILE):
        print("✅ Loading from cache...")
        return pd.read_csv(CACHE_FILE)

    print("🔄 Fetching fresh data from APIs...")
    hdi_df = fetch_hdi_data()
    if hdi_df.empty:
        raise Exception("Failed to fetch HDI data")
    wb_df = fetch_world_bank_data_efficient()
    if wb_df.empty:
        raise Exception("Failed to fetch World Bank data")

    df = wb_df.merge(hdi_df, on='iso3', how='inner')
    df = df.dropna(subset=['population', 'hdi'])
    df.to_csv(CACHE_FILE, index=False)
    print(f"✅ Data cached. Total countries: {len(df)}")
    return df

# --- APP FACTORY ---
def create_app(df):
    app = dash.Dash(__name__,
                    external_stylesheets=[
                        'https://codepen.io/chriddyp/pen/bWLwgP.css',
                        'https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;500&display=swap'
                    ])
    app.title = "Global Development Dashboard"
    server = app.server  # for deployment  # noqa: F841

    # Ensure consistent country column
    if 'country_x' in df.columns:
        df = df.rename(columns={'country_x': 'country'})
    if 'country_y' in df.columns:
        df = df.drop('country_y', axis=1)

    app.layout = html.Div(
        style={'backgroundColor': DARK_BG, 'color': TEXT_COLOR, 'fontFamily': 'Roboto', 'padding': '20px'},
        children=[
            html.H1("🌍 Global Development Dashboard",
                    style={'textAlign': 'center', 'marginBottom': '20px', 'color': PRIMARY_COLOR}),
            dcc.Dropdown(
                id='country-filter',
                options=[{'label': c, 'value': c} for c in sorted(df['country'].unique())],
                value=[],
                multi=True,
                style={
                    'backgroundColor': CARD_BG,
                    'color': TEXT_COLOR,
                    'borderColor': PRIMARY_COLOR,
                    'width': '100%'
                }
            ),
            dcc.Graph(id='choropleth-map', style={'height': '500px', 'marginTop': '20px'}),
            html.Div([
                dcc.Graph(id='hdi-gdp-scatter', className='six columns'),
                dcc.Graph(id='population-bar', className='six columns'),
            ], className='row'),
            html.Div([
                dcc.Graph(id='literacy-bar', className='six columns'),
                dcc.Graph(id='gdp-comparison', className='six columns'),
            ], className='row'),
            html.Div([
                html.P("Data: World Bank (2020 - 2023) & UNDP HDR (HDI 2022)",
                       style={'textAlign': 'center', 'marginTop': '20px', 'opacity': 0.7})
            ])
        ]
    )

    @app.callback(Output('choropleth-map', 'figure'), Input('country-filter', 'value'))
    def update_map(countries):
        dff = df if not countries else df[df['country'].isin(countries)]
        fig = px.choropleth(
            dff, locations='iso3', color='hdi',
            hover_name='country', color_continuous_scale='Plasma',
            range_color=(0.3, 1.0), title='Human Development Index (HDI) — 2022'
        )
        fig.update_layout(plot_bgcolor=CARD_BG, paper_bgcolor=CARD_BG, font_color=TEXT_COLOR)
        return fig

    @app.callback(
        [Output('hdi-gdp-scatter', 'figure'),
         Output('population-bar', 'figure'),
         Output('literacy-bar', 'figure'),
         Output('gdp-comparison', 'figure')],
        Input('country-filter', 'value')
    )
    def update_charts(countries):
        dff = df if not countries else df[df['country'].isin(countries)]
        top15 = dff.nlargest(15, 'population')

        scatter = px.scatter(top15, x='gdp_per_capita', y='hdi', size='population', color='hdi',
                             hover_name='country', title='HDI vs GDP per Capita')
        scatter.update_layout(plot_bgcolor=CARD_BG, paper_bgcolor=CARD_BG, font_color=TEXT_COLOR)

        pop = px.bar(top15, x='country', y='population', color='population',
                     title='Top 15 Countries by Population')
        pop.update_layout(plot_bgcolor=CARD_BG, paper_bgcolor=CARD_BG, font_color=TEXT_COLOR, xaxis_tickangle=-45)

        lit_df = dff.dropna(subset=['literacy']).nlargest(15, 'literacy')
        literacy = px.bar(lit_df, x='country', y='literacy', title='Top Literacy Rates (%)')
        literacy.update_layout(plot_bgcolor=CARD_BG, paper_bgcolor=CARD_BG, font_color=TEXT_COLOR, xaxis_tickangle=-45)

        gdp_melt = dff.melt(id_vars=['country'], value_vars=['gdp_nominal', 'gdp_ppp'],
                            var_name='GDP Type', value_name='GDP (USD)')
        gdp = px.bar(gdp_melt, x='country', y='GDP (USD)', color='GDP Type', barmode='group',
                     title='GDP Nominal vs GDP (PPP)')
        gdp.update_layout(plot_bgcolor=CARD_BG, paper_bgcolor=CARD_BG, font_color=TEXT_COLOR, xaxis_tickangle=-45)

        return scatter, pop, literacy, gdp

    return app

# --- ENTRY POINT ---
if __name__ == '__main__':
    try:
        df = fetch_or_load_data()
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        # Fallback dummy data
        df = pd.DataFrame({
            'country': ['Global'],
            'iso3': ['WLD'],
            'hdi': [0.73],
            'population': [8e9],
            'literacy': [87],
            'gdp_per_capita': [12500],
            'gdp_nominal': [100e12],
            'gdp_ppp': [150e12]
        })

    app = create_app(df)
    app.run(debug=True)

