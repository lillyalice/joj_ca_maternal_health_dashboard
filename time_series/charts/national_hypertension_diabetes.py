"""
time_series/charts/national_hypertension_diabetes.py

National (CDC) diabetes and hypertension charts for adult mothers: diabetes
trends and rates by age group for Black mothers, and gestational
hypertension by race, from the CDC Maternal Health Longitudinal Analysis
notebook.

"""

# importing libraries

import streamlit as st
from streamlit_echarts import st_echarts, JsCode
from time_series.common import CHART_KEY
from time_series.data import NATIONAL_AGE_GROUPS, RACE_LABELS
from time_series.charts.national_maternal_age import (
    AGE_GROUP_COLORS, BLACK, PCT_FORMAT, RACE_COLORS, month_labels)

GESTATIONAL = ['gestational_diabetes', 'gestational_hypertension']

YEAR_ONLY = JsCode("function (v) { return v.slice(0, 4); }").js_code


def rates_by(conditions, keys):
    """ percent of births with a condition, among births where it was recorded

    Parameters
    ----------
    conditions : DataFrame
        output of load_national_conditions(), filtered as needed
    keys : list
        columns to group by

    Returns
    -------
    Returns a Series of percentages indexed by keys.
    """

    totals = conditions.groupby(keys)[['yes', 'known']].sum()
    return totals['yes'] / totals['known'] * 100


def smoothed(rates):
    # 3-month moving average, as in the notebook
    return rates.rolling(3, min_periods=1).mean()


def line(name, values, color, **extra):
    return {"name": name, "type": "line", "data": [round(v, 2) for v in values],
            "lineStyle": {"width": 2.5, "color": color}, "itemStyle": {"color": color},
            "tooltip": {"valueFormatter": PCT_FORMAT}, **extra}


def base_options():
    return {
        "tooltip": {"trigger": "axis"},
        "toolbox": {"show": True, "left": "left", "top": "top",
                    "feature": {"dataView": {"readOnly": True}, "saveAsImage": {}}},
    }


def rate_axis(name, **extra):
    return {"type": "value", "name": name, "nameLocation": "middle", "nameGap": 45,
            "axisLabel": {"formatter": "{value}%"},
            "splitLine": {"lineStyle": {"type": "dashed", "opacity": 0.3}}, **extra}


def render_diabetes_trend_chart(conditions):
    """ draws yearly pre-pregnancy and gestational diabetes rates, Black mothers

    Parameters
    ----------
    conditions : DataFrame
        output of load_national_conditions()

    Returns
    -------
    None.
    """

    black = conditions[conditions['race_label'] == BLACK]
    rates = rates_by(black, ['year', 'condition']).unstack()
    pre, gest = rates['pre_pregnancy_diabetes'], rates['gestational_diabetes']
    first, last = rates.index[0], rates.index[-1]

    # title from the notebook
    st.markdown("**National Longitudinal Trends in Metabolic Risk Factors Among Black Mothers (2014–2024)**  \n"
                "United States")

    options = base_options()
    options.update({
        "legend": {"top": 0, "left": "center"},
        "grid": {"left": 70, "right": 30, "top": 50, "bottom": 50},
        "xAxis": {"type": "category", "data": [str(y) for y in rates.index], "name": "Data Year",
                  "nameLocation": "middle", "nameGap": 30},
        "yAxis": rate_axis("Percentage of Live Births (%)", min=0),
        "series": [
            line("Pre-Pregnancy Diabetes", pre, '#1f77b4', symbol="circle", symbolSize=8),
            line("Gestational Diabetes", gest, '#ff7f0e', symbol="rect", symbolSize=8),
        ],
    })
    st_echarts(options=options, height="460px", key=CHART_KEY)

    st.info(
        f"**Diabetes is rising among Black mothers, before and during pregnancy.** Gestational diabetes went from "
        f"{gest[first]:.1f}% of births in {first} to {gest[last]:.1f}% in {last}, with the biggest jump "
        f"from 2019 ({gest[2019]:.1f}%) to 2020 ({gest[2020]:.1f}%). Diabetes before pregnancy rose from {pre[first]:.1f}% to "
        f"{pre[last]:.1f}%.",
        icon="💡"
    )

    with st.expander("About this chart"):
        st.markdown(
            "Each line shows the share of births to adult (18+) Black mothers in the US where the condition was "
            "marked on the birth certificate, out of births where the status was recorded. Pre-pregnancy diabetes "
            "was diagnosed before the pregnancy; gestational diabetes was diagnosed during it.\n\n"
            "Hover over a year to see both values. Click an item in the legend to hide or show it."
        )


def render_conditions_by_age_chart(conditions):
    """ draws smoothed monthly gestational diabetes and hypertension by age group

    Two stacked panels for Black mothers, one line per age group, with a
    3-month moving average.

    Parameters
    ----------
    conditions : DataFrame
        output of load_national_conditions()

    Returns
    -------
    None.
    """

    black = conditions[(conditions['race_label'] == BLACK) & conditions['condition'].isin(GESTATIONAL)]
    rates = rates_by(black, ['condition', 'date', 'age_group']).unstack()
    diabetes, hypertension = (smoothed(rates.loc[c]) for c in GESTATIONAL)
    dates = month_labels(diabetes.index)

    # title from the notebook
    st.markdown("**Smoothed Monthly Gestational Diabetes and Hypertension Rates Among Black Mothers (2014–2024)**  \n"
                "United States, 3-Month Moving Avg")

    series = []
    for panel, table in enumerate([diabetes, hypertension]):
        for i, group in enumerate(NATIONAL_AGE_GROUPS):
            series.append(line(group, table[group], AGE_GROUP_COLORS[i], showSymbol=False,
                               xAxisIndex=panel, yAxisIndex=panel))

    # two stacked panels; hovering over one only shows that panel's values
    options = base_options()
    title_style = {"fontSize": 13, "fontWeight": "bold"}
    options.update({
        "legend": {"data": NATIONAL_AGE_GROUPS, "top": 0, "left": "center"},
        "title": [
            {"text": "Gestational Diabetes", "left": "center", "top": 28, "textStyle": title_style},
            {"text": "Gestational Hypertension", "left": "center", "top": "51%", "textStyle": title_style},
        ],
        "grid": [{"left": 70, "right": 30, "top": 58, "height": "34%"},
                 {"left": 70, "right": 30, "top": "57%", "height": "34%"}],
        "xAxis": [
            {"type": "category", "data": dates, "gridIndex": 0, "axisLabel": {"show": False}},
            {"type": "category", "data": dates, "gridIndex": 1, "name": "Timeline", "nameLocation": "middle",
             "nameGap": 30, "axisLabel": {"interval": 11, "formatter": YEAR_ONLY}},
        ],
        "yAxis": [rate_axis("Rate (%)", gridIndex=0, min=0), rate_axis("Rate (%)", gridIndex=1, min=0)],
        "series": series,
    })
    st_echarts(options=options, height="620px", key=CHART_KEY)

    yearly = rates_by(black, ['condition', 'year', 'age_group']).unstack()
    first, last = yearly.index.get_level_values('year').min(), yearly.index.get_level_values('year').max()
    hyp, dia = yearly.loc['gestational_hypertension'], yearly.loc['gestational_diabetes']
    young, old = NATIONAL_AGE_GROUPS[0], NATIONAL_AGE_GROUPS[-1]
    st.info(
        f"**Rates rose for Black mothers of every age, not only older ones.** From {first} to {last}, gestational "
        f"hypertension rose from {hyp.loc[first, young]:.1f}% to {hyp.loc[last, young]:.1f}% for mothers "
        f"{young.replace('-', '–')} and from {hyp.loc[first, old]:.1f}% to {hyp.loc[last, old]:.1f}% for mothers "
        f"{old}. Gestational diabetes rose from {dia.loc[first, young]:.1f}% to {dia.loc[last, young]:.1f}% and "
        f"from {dia.loc[first, old]:.1f}% to {dia.loc[last, old]:.1f}%, and is much more common among older mothers.",
        icon="💡"
    )

    with st.expander("About this chart"):
        st.markdown(
            "Each line shows the share of births to Black mothers in that age group where the condition was marked "
            "on the birth certificate, out of births where the status was recorded. Each point averages that month "
            "with the two months before it, which smooths out month-to-month noise.\n\n"
            "Hover over a panel to see every age group's value. Click an age group in the legend to hide or show "
            "it in both panels."
        )


def render_hypertension_by_race_chart(conditions):
    """ draws smoothed monthly gestational hypertension rates by race

    Parameters
    ----------
    conditions : DataFrame
        output of load_national_conditions()

    Returns
    -------
    None.
    """

    hyp = conditions[conditions['condition'] == 'gestational_hypertension']
    monthly = smoothed(rates_by(hyp, ['date', 'race_label']).unstack())

    # title from the notebook
    st.markdown("**National Gestational Hypertension Longitudinal Disparities (2014–2024)**  \n"
                "United States, 3-Month Rolling Average Across All 6 NCHS Demographic Cohorts")

    # Black mothers' line drawn thicker, as in the mean age by race chart
    series = []
    for race in RACE_LABELS.values():
        is_black = race == BLACK
        series.append(line(race, monthly[race], RACE_COLORS[race], showSymbol=False, z=3 if is_black else 2))
        series[-1]["lineStyle"].update({"width": 3.5 if is_black else 2, "opacity": 1 if is_black else 0.85})

    options = base_options()
    options.update({
        "legend": {"data": list(RACE_LABELS.values()), "top": 0, "left": "center"},
        "grid": {"left": 70, "right": 30, "top": 70, "bottom": 50},
        "xAxis": {"type": "category", "data": month_labels(monthly.index), "name": "Timeline",
                  "nameLocation": "middle", "nameGap": 30,
                  "axisLabel": {"interval": 11, "formatter": YEAR_ONLY}},
        "yAxis": rate_axis("Gestational Hypertension Rate (%)", min=0),
        "series": series,
    })
    st_echarts(options=options, height="460px", key=CHART_KEY)

    yearly = rates_by(hyp, ['year', 'race_label']).unstack()
    first, last = yearly.index[0], yearly.index[-1]
    highest = yearly.loc[last].sort_values(ascending=False)
    st.info(
        f"**Gestational hypertension rose for every group, and Black mothers stay well above White mothers.** "
        f"From {first} to {last}, the rate for Black mothers went from {yearly.loc[first, BLACK]:.1f}% to "
        f"{yearly.loc[last, BLACK]:.1f}%, compared with {yearly.loc[first, 'White']:.1f}% to "
        f"{yearly.loc[last, 'White']:.1f}% for White mothers. In {last}, the highest rates were among "
        f"{highest.index[0]} ({highest.iloc[0]:.1f}%) and {highest.index[1]} ({highest.iloc[1]:.1f}%) mothers.",
        icon="💡"
    )

    with st.expander("About this chart"):
        st.markdown(
            "Each line shows the share of births to adult (18+) mothers where gestational hypertension was marked on "
            "the birth certificate, out of births where the status was recorded, by the mother's race. Each point "
            "averages that month with the two months before it. NHOPI is Native Hawaiian or Other Pacific Islander; "
            "AIAN is American Indian or Alaska Native.\n\n"
            "Hover over the chart to see every group's value. Click a group in the legend to hide or show it."
        )
