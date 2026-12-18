"""
app.py

This file creates the California Maternal Health Disparities Dashboard
using ECharts.

Run in terminal with: streamlit run app.py

"""

# importing libraries

import streamlit as st
import os
import base64
from map_tab import render_map_tab
from time_series import render_time_series_tab
from community_insights import render_community_insights_tab

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# setting up page configurations
st.set_page_config(page_title='California Maternal Health Dashboard', layout="wide")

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

# MAP TAB
with map_tab:
    render_map_tab()


# TIME SERIES TAB
with ts_tab:
    render_time_series_tab()


# COMMUNITY INSIGHTS TAB
with eda_tab:
    render_community_insights_tab()

# Community Insights aggregate data integration
