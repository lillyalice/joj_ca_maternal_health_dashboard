"""
time_series/charts/national_maternal_age.py

National (CDC) maternal age charts: the shift in the age mix of adult Black
mothers, and mean maternal age by race, from the CDC National Trends Race
and Age notebook.

"""

# importing libraries

import streamlit as st
from streamlit_echarts import st_echarts, JsCode
from time_series.common import CHART_KEY
from time_series.data import NATIONAL_AGE_GROUPS, RACE_LABELS

# colors from the notebook
AGE_GROUP_COLORS = ['#7570b3', '#1b9e77', '#e7298a', '#66a61e', '#e6ab02']
MEAN_AGE_COLOR = '#2b5c8f'
RACE_COLORS = {
    'Asian': '#2b5c8f', 'White': '#1b9e77', 'More than one race': '#7570b3',
    'Black / African American': '#e7298a', 'NHOPI': '#e6ab02', 'AIAN': '#d95f02',
}
BLACK = 'Black / African American'

PCT_FORMAT = JsCode("function (v) { return v == null ? '' : v.toFixed(1) + '%'; }").js_code
AGE_FORMAT = JsCode("function (v) { return v == null ? '' : v.toFixed(2) + ' yrs'; }").js_code


def month_labels(dates):
    return [d.strftime('%Y-%m') for d in dates]


def render_black_age_mix_chart(births):
    """ draws the shift in adult Black maternal age distribution (two panels)

    Top panel: each age group's share of adult Black births per month.
    Bottom panel: monthly mean age of adult Black mothers at delivery.

    Parameters
    ----------
    births : DataFrame
        output of load_national_births()

    Returns
    -------
    None.
    """

    black = births[births['race'] == '02']

    # share of each month's adult Black births in each age group
    counts = black.pivot_table(index='date', columns='age_group', values='births', aggfunc='sum')
    shares = counts.div(counts.sum(axis=1), axis=0) * 100

    # monthly mean age = summed ages / births
    monthly = black.groupby('date')[['births', 'age_sum']].sum()
    mean_age = monthly['age_sum'] / monthly['births']

    dates = month_labels(shares.index)

    # title from the notebook
    st.markdown(
        "**Shift in Adult Black Maternal Age Distribution (18+, 2014–2024)**  \n"
        "United States"
    )

    series = [
        {"name": group, "type": "line", "xAxisIndex": 0, "yAxisIndex": 0, "showSymbol": False,
         "data": [round(v, 2) for v in shares[group]],
         "lineStyle": {"width": 2.5, "color": AGE_GROUP_COLORS[i]}, "itemStyle": {"color": AGE_GROUP_COLORS[i]},
         "tooltip": {"valueFormatter": PCT_FORMAT}}
        for i, group in enumerate(NATIONAL_AGE_GROUPS)
    ]

    # notebook annotations at the start and end of the line, labeled with that year's average age
    first_label, last_label = dates[0], dates[-1]
    yearly_mean = black.groupby('year')['age_sum'].sum() / black.groupby('year')['births'].sum()
    series.append({
        "name": "Monthly Mean Age", "type": "line", "xAxisIndex": 1, "yAxisIndex": 1, "showSymbol": False,
        "data": [round(v, 2) for v in mean_age], "tooltip": {"valueFormatter": AGE_FORMAT},
        "lineStyle": {"width": 3, "color": MEAN_AGE_COLOR}, "itemStyle": {"color": MEAN_AGE_COLOR},
        "markPoint": {
            "symbol": "circle", "symbolSize": 8, "itemStyle": {"color": "#d95f02"},
            "label": {"show": True, "fontWeight": "bold", "color": MEAN_AGE_COLOR, "backgroundColor": "#fff",
                      "borderColor": MEAN_AGE_COLOR, "borderWidth": 1, "padding": 4, "position": "top"},
            "data": [
                {"coord": [first_label, round(mean_age.iloc[0], 2)],
                 "label": {"formatter": f"{first_label[:4]} Avg: {yearly_mean.iloc[0]:.2f} yrs", "position": "right"}},
                {"coord": [last_label, round(mean_age.iloc[-1], 2)],
                 "label": {"formatter": f"{last_label[:4]} Avg: {yearly_mean.iloc[-1]:.2f} yrs", "position": "left"}},
            ],
        },
    })

    # EChart configuration; two stacked panels on the same timeline, labels from the notebook.
    # Each panel's hover tooltip only shows that panel's values
    options = {
        "tooltip": {"trigger": "axis"},
        "legend": {"data": NATIONAL_AGE_GROUPS, "top": 0, "left": "center"},
        # the bottom panel's title from the notebook, placed just above that panel
        "title": {"text": "Trend in Mean Adult Black Maternal Age at Delivery (18+)", "left": "center",
                  "top": "54%", "textStyle": {"fontSize": 13, "fontWeight": "bold"}},
        "toolbox": {"show": True, "left": "left", "top": "top",
                    "feature": {"dataView": {"readOnly": True}, "saveAsImage": {}}},
        "grid": [{"left": 70, "right": 30, "top": 40, "height": "38%"},
                 {"left": 70, "right": 30, "top": "61%", "height": "29%"}],
        "xAxis": [
            {"type": "category", "data": dates, "gridIndex": 0, "axisLabel": {"show": False}},
            {"type": "category", "data": dates, "gridIndex": 1, "name": "Timeline (Year)",
             "nameLocation": "middle", "nameGap": 30,
             "axisLabel": {"interval": 11, "formatter": JsCode("function (v) { return v.slice(0, 4); }").js_code}},
        ],
        "yAxis": [
            {"type": "value", "gridIndex": 0, "name": "% of Adult Black Births (18+)", "nameLocation": "middle",
             "nameGap": 45, "axisLabel": {"formatter": "{value}%"},
             "splitLine": {"lineStyle": {"type": "dashed", "opacity": 0.3}}},
            {"type": "value", "gridIndex": 1, "name": "Average Age (Years)", "nameLocation": "middle",
             "nameGap": 45, "scale": True, "splitLine": {"lineStyle": {"type": "dashed", "opacity": 0.3}}},
        ],
        "series": series,
    }

    st_echarts(options=options, height="560px", key=CHART_KEY)

    # key takeaway, adapted from the notebook's key findings; yearly numbers come from the data
    yearly = black.groupby(['year', 'age_group'])['births'].sum().unstack()
    yearly_share = yearly.div(yearly.sum(axis=1), axis=0) * 100
    first, last = yearly_share.index[0], yearly_share.index[-1]
    st.info(
        f"**Black mothers are having children later.** Nationally, mothers aged 18–24 went from "
        f"{yearly_share.loc[first, '18-24']:.1f}% of adult Black births in {first} to "
        f"{yearly_share.loc[last, '18-24']:.1f}% in {last}, while mothers 30 and older grew from "
        f"{yearly_share.loc[first, ['30-34', '35-39', '40+']].sum():.1f}% to "
        f"{yearly_share.loc[last, ['30-34', '35-39', '40+']].sum():.1f}%. The average age at delivery rose from "
        f"{yearly_mean.loc[first]:.2f} to {yearly_mean.loc[last]:.2f} years.",
        icon="💡"
    )

    with st.expander("About this chart"):
        st.markdown(
            "The top panel shows each age group's share of births to adult (18+) Black mothers in the US each "
            "month; the lines add up to 100% for every month. The bottom panel shows the average age of those "
            "mothers at delivery each month.\n\n"
            "The two panels are shown together because they're two views of the same change. The average age "
            "in the bottom panel is a summary of the age mix in the top panel, so as the share of mothers "
            "18–24 shrinks and the share of mothers 30 and older grows, the average age rises.\n\n"
            "Hover over the chart to see every value for that month. Click an age group in the legend to hide "
            "or show it."
        )


def render_mean_age_by_race_chart(births):
    """ draws the comparative trend in mean adult maternal age by race

    Parameters
    ----------
    births : DataFrame
        output of load_national_births()

    Returns
    -------
    None.
    """

    monthly = births.groupby(['date', 'race_label'])[['births', 'age_sum']].sum()
    mean_age = (monthly['age_sum'] / monthly['births']).unstack()
    dates = month_labels(mean_age.index)

    # title from the notebook
    st.markdown("**Comparative Trend in Mean Adult Maternal Age by Race (18+, 2014–2024)**  \nUnited States")

    # Black mothers' line drawn thicker, as in the notebook
    series = []
    for race in RACE_LABELS.values():
        is_black = race == BLACK
        series.append({
            "name": race, "type": "line", "showSymbol": False, "z": 3 if is_black else 2,
            "data": [round(v, 2) for v in mean_age[race]],
            "lineStyle": {"width": 3.5 if is_black else 2, "opacity": 1 if is_black else 0.85,
                          "color": RACE_COLORS[race]},
            "itemStyle": {"color": RACE_COLORS[race]},
        })

    options = {
        "tooltip": {"trigger": "axis", "valueFormatter": AGE_FORMAT},
        "legend": {"data": list(RACE_LABELS.values()), "top": 0, "left": "center"},
        "toolbox": {"show": True, "left": "left", "top": "top",
                    "feature": {"dataView": {"readOnly": True}, "saveAsImage": {}}},
        "grid": {"left": 70, "right": 30, "top": 70, "bottom": 50},
        "xAxis": {"type": "category", "data": dates, "name": "Timeline (Year)", "nameLocation": "middle",
                  "nameGap": 30,
                  "axisLabel": {"interval": 11, "formatter": JsCode("function (v) { return v.slice(0, 4); }").js_code}},
        "yAxis": {"type": "value", "scale": True, "name": "Mean Maternal Age at Delivery (Years)",
                  "nameLocation": "middle", "nameGap": 45,
                  "splitLine": {"lineStyle": {"type": "dashed", "opacity": 0.3}}},
        "series": series,
    }

    st_echarts(options=options, height="460px", key=CHART_KEY)

    # key takeaway; yearly change per race, from the data
    yearly = births.groupby(['year', 'race_label'])[['births', 'age_sum']].sum()
    yearly_mean = (yearly['age_sum'] / yearly['births']).unstack()
    first, last = yearly_mean.index[0], yearly_mean.index[-1]
    change = (yearly_mean.loc[last] - yearly_mean.loc[first]).sort_values(ascending=False)
    st.info(
        f"**Every group is having children later, and Black mothers the most.** From {first} to {last}, the "
        f"average age of adult Black mothers at delivery rose {change[BLACK]:.2f} years "
        f"({yearly_mean.loc[first, BLACK]:.2f} to {yearly_mean.loc[last, BLACK]:.2f}), the largest increase of "
        f"any group. The next largest was {change.index[1]} at {change.iloc[1]:.2f} years.",
        icon="💡"
    )

    with st.expander("About this chart"):
        st.markdown(
            "Each line shows the average age at delivery of adult (18+) mothers in the US each month, by the "
            "mother's race as recorded on the birth certificate. NHOPI is Native Hawaiian or Other Pacific "
            "Islander; AIAN is American Indian or Alaska Native.\n\n"
            "The 2015 bump in the NHOPI line is most likely a recording artifact, not a real change. About 2,500 "
            "births labeled NHOPI in 2015 have no health condition information recorded, and those mothers are "
            "older on average. Without them, 2015 is in line with 2014 and 2016.\n\n"
            "Hover over the chart to see every group's value for that month. Click a group in the legend to "
            "hide or show it."
        )
