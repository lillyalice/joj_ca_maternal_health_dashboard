"""
app.py

This file creates the California Maternal Health Disparities Dashboard
using ECharts.

Run in terminal with: streamlit run app.py

"""

# importing libraries

import streamlit as st
import pandas as pd
import requests
import os
import base64
from streamlit_echarts import st_echarts, Map, JsCode
from data_loader import load_snapshot_data, load_crime_data, get_variable_config
from time_series import render_time_series_tab
from community_insights import render_community_insights_tab

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# setting up page configurations
st.set_page_config(page_title='California Maternal Health Dashboard', layout="wide")

# caches loaded snapshot and crime  data for ease of access
@st.cache_data
def get_snapshot_data():
    return load_snapshot_data()

@st.cache_data
def get_crime_data():
    return load_crime_data()

# cacheing california geoJSON data

@st.cache_data
def get_ca_geojson(_fips_to_name):

    # public county boundary file
    url = "https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json"

    # downloads the file and parses it from raw text into a dictionary structure
    geojson = requests.get(url).json()
    geojson['features'] = [f for f in geojson['features'] if f['id'].startswith('06')] # California's state code is 06; discards every other county
    for feature in geojson['features']:
        fips = feature['id'] # grabs the shape's FIPS code if in California
        feature['properties']['name'] = _fips_to_name.get(fips, fips)
    return geojson

# calling functions; the outputs will be stored in the three specified variables

snapshot_df = get_snapshot_data()
crime_df = get_crime_data()
variables = get_variable_config()

# pairing the FIPS and county name together and placing them into a dictionary

fips_to_name = dict(zip(snapshot_df['FIPS'], snapshot_df['COUNTY_NAME_SHORT']))

# pulling the geojson from these pairs and wrapping then in EChart's Map object
geojson = get_ca_geojson(fips_to_name)
ca_map = Map(map_name="CA_counties", geo_json=geojson)

##################################
# BEGINNING OF DASHBOARD CREATION
##################################

# page styling (tabs, header, stat cards) shared by every tab
with open(os.path.join(BASE_DIR, "style.css")) as css:
    st.markdown(f"<style>{css.read()}</style>", unsafe_allow_html=True)

# header: the Jewel of Justice logo on its own line, linking to their website, above the title
@st.cache_data
def get_logo_base64():
    with open(os.path.join(BASE_DIR, "jojLogo.png"), "rb") as f:
        return base64.b64encode(f.read()).decode()

st.markdown(
    f'<div class="dash-header">'
    f'<a href="https://jewelofjustice.com/" target="_blank" rel="noopener noreferrer" '
    f'title="Jewel of Justice website">'
    f'<img src="data:image/png;base64,{get_logo_base64()}" alt="Jewel of Justice"></a>'
    f'<h1>Maternal Health Dashboard</h1>'
    # PLACEHOLDER intro line; wording to be confirmed by the team
    f'<p>How maternal health in Fresno County compares with California and the United States, '
    f'with a focus on Black mothers.</p>'
    f'</div>',
    unsafe_allow_html=True
)

# Creating the dashboard tabs
map_tab, ts_tab, eda_tab = st.tabs([
    "Map",
    "Time Series",
    "Community Insights"
])

# TIME SERIES TAB
with ts_tab:
    render_time_series_tab()


# COMMUNITY INSIGHTS TAB
with eda_tab:
    render_community_insights_tab()


# MAP TAB
with map_tab:

    # variable picker; buttons like the Time Series tab, so the page has no sidebar.
    # Clicking the selected button again would leave nothing selected, so the last
    # variable is saved and handed back to the widget on every run
    def remember_variable():
        if st.session_state["map_var"] is not None:
            st.session_state["map_var_pref"] = st.session_state["map_var"]

    st.session_state["map_var"] = st.session_state.get("map_var_pref", list(variables)[0])
    selected_var = st.pills(
        "Choose a variable:", list(variables), key="map_var", on_change=remember_variable
    )

    # Get the configuration for the selected variable
    var = variables[selected_var]

    # Determine whether the variable has a time dimension
    selected_year = None

    if var['has_time_dimension']:
        selected_year = st.slider(
            "Select year:", 2016, 2024
        )

    # Prepare the data for the selected variable
    if var['has_time_dimension']:

        year_data = crime_df[
            crime_df['year'] == selected_year
        ][['FIPS', var['column'], 'COUNTY_NAME_SHORT']].copy()

        year_data['value'] = (
            year_data[var['column']] * var['scale_factor']
        )

        display_df = snapshot_df[
            ['FIPS', 'COUNTY_NAME_SHORT']
        ].merge(
            year_data[['FIPS', 'value']],
            on='FIPS',
            how='left'
        )

    else:
        display_df = snapshot_df.copy()

        display_df['value'] = (
            display_df[var['column']] * var['scale_factor']
        )

    # Convert county values into ECharts map data
    map_data = [
        {
            "name": row['COUNTY_NAME_SHORT'],
            "value": (
                row['value']
                if pd.notnull(row['value'])
                else None
            )
        }
        for _, row in display_df.iterrows()
    ]

    # Format values for map tooltips
    if var['value_type'] == 'percent':
        value_fmt = "params.value.toFixed(1) + '%'"

    elif var['value_type'] == 'count':
        value_fmt = (
            "Math.round(params.value) + '"
            + var['suffix']
            + "'"
        )

    else:
        value_fmt = "params.value.toFixed(2)"

    tooltip_formatter = JsCode(
        "function (params) {"
        + "if (params.value == null) { "
        + "return params.name + ': Data Unavailable'; "
        + "}"
        + f"return params.name + ': ' + {value_fmt};"
        + "}"
    ).js_code

    # Display the map heading
    st.subheader(
        f"{selected_var} by County",
        divider="violet"
    )

    # ECharts configuration
    options = {
        "tooltip": {
            "trigger": "item",
            "formatter": tooltip_formatter
        },
        "toolbox": {
            "show": True,
            "left": "left",
            "top": "top",
            "feature": {
                "dataView": {"readOnly": False},
                "restore": {},
                "saveAsImage": {}
            }
        },
        "visualMap": {
            "min": var['vis_min'],
            "max": var['vis_max'],
            "left": "left",
            "top": "bottom",
            "text": ["High", "Low"],
            "calculable": True,
            "inRange": {
                "color": var['color_range']
            }
        },
        "series": [{
            "name": selected_var,
            "type": "map",
            "map": "CA_counties",
            "roam": True,
            "emphasis": {
                "label": {"show": True}
            },
            "data": map_data
        }]
    }

    # the map on the left, Fresno County and statewide numbers on the right
    map_col, stats_col = st.columns([3, 2], gap="large")

    with map_col:
        # Render the California map
        st_echarts(
            options=options,
            map=ca_map,
            height="600px"
        )

    # Display county and statewide statistics
    with stats_col:
        st.subheader(
            "Fresno County",
            divider="gray"
        )

        fresno_rows = display_df[
            display_df['COUNTY_NAME_SHORT'] == 'Fresno'
        ]

        valid_ranked = display_df[
            display_df['value'].notnull()
        ].sort_values(
            'value',
            ascending=False
        ).reset_index(drop=True)

        if not fresno_rows.empty:
            fresno_row = fresno_rows.iloc[0]

            if pd.notnull(fresno_row['value']):
                st.metric(
                    selected_var,
                    f"{fresno_row['value']:.2f}{var['suffix']}",
                    border=True
                )

                fresno_rank = (
                    valid_ranked[
                        valid_ranked['COUNTY_NAME_SHORT'] == 'Fresno'
                    ].index[0] + 1
                )

                st.metric(
                    "Statewide Rank",
                    f"#{fresno_rank} of {len(valid_ranked)}",
                    border=True
                )

        st.subheader(
            "Statewide Context",
            divider="gray"
        )

        valid = display_df[
            display_df['value'].notnull()
        ]

        if len(valid) > 0:
            st.metric(
                "Statewide Average",
                f"{valid['value'].mean():.1f}{var['suffix']}",
                border=True
            )

            st.metric(
                "Highest",
                f"{valid['value'].max():.1f}{var['suffix']}",
                border=True
            )

            st.metric(
                "Lowest",
                f"{valid['value'].min():.1f}{var['suffix']}",
                border=True
            )

    # Create the downloadable county table
    table_df = display_df[
        ['COUNTY_NAME_SHORT', 'value']
    ].copy()

    table_df.columns = [
        'County',
        selected_var
    ]

    table_df = table_df.sort_values(
        selected_var,
        ascending=False,
        na_position='last'
    )

    # the full county table, folded away so the map and numbers stay up front
    with st.expander("County table and download"):
        st.dataframe(
            table_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                selected_var: st.column_config.NumberColumn(
                    format="%.1f"
                )
            }
        )

        st.download_button(
            "Download this table as CSV",
            table_df.to_csv(index=False),
            file_name=(
                f"{selected_var.replace(' ', '_').replace('/', '_')}.csv"
            ),
            mime="text/csv"
        )
