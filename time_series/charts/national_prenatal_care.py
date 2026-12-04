"""
time_series/charts/national_prenatal_care.py

National (CDC) prenatal care timing charts for adult mothers: when Black
mothers began prenatal care, and 1st-trimester care by race, from the CDC
National Trends Race and Age notebook.

"""

# importing libraries

import streamlit as st
from streamlit_echarts import st_echarts, JsCode
from time_series.common import CHART_KEY
from time_series.data import RACE_LABELS
from time_series.charts.national_maternal_age import BLACK, PCT_FORMAT, RACE_COLORS, month_labels

# care categories (PRECARE5 codes 1-4) with the notebook's labels and colors
TRIMESTERS = {
    '1': ('1st Trimester (Early)', '#e7298a'),
    '2': ('2nd Trimester', '#1b9e77'),
    '3': ('3rd Trimester (Late)', '#e6ab02'),
    '4': ('No Prenatal Care', '#d95f02'),
}

YEAR_ONLY = JsCode("function (v) { return v.slice(0, 4); }").js_code


def monthly_shares(prenatal, by):
    """ percent of births in each care category per month

    Parameters
    ----------
    prenatal : DataFrame
        output of load_national_prenatal()
    by : list
        extra columns to keep apart (e.g. ['race_label']), or []

    Returns
    -------
    Returns a dataframe indexed by date (and by), one column per care code.
    """

    counts = prenatal.pivot_table(index=['date'] + by, columns='trimester', values='births', aggfunc='sum')
    return counts.div(counts.sum(axis=1), axis=0) * 100


def yearly_shares(prenatal, by):
    counts = prenatal.pivot_table(index=['year'] + by, columns='trimester', values='births', aggfunc='sum')
    return counts.div(counts.sum(axis=1), axis=0) * 100


def trend(values):
    # centered 12-month rolling average, as in the notebook, to filter out seasonal noise
    return values.rolling(12, center=True).mean()


def rounded(values):
    return [None if v != v else round(v, 2) for v in values]


def render_care_timing_chart(prenatal):
    """ draws the 2x2 grid of prenatal care timing for adult Black mothers

    Each panel is one care category: the monthly share, faint, and its
    12-month trend.

    Parameters
    ----------
    prenatal : DataFrame
        output of load_national_prenatal()

    Returns
    -------
    None.
    """

    black = prenatal[prenatal['race_label'] == BLACK]
    shares = monthly_shares(black, [])
    dates = month_labels(shares.index)

    # title from the notebook
    st.markdown("**Prenatal Care Timing: Adult Black Mothers (18+, 2014–2024)**  \nUnited States")

    # 2x2 panels; each panel has its own y-axis scale, since No Prenatal Care is a few percent
    lefts, tops = ["10%", "60%"], [60, "56%"]
    grids, x_axes, y_axes, titles, series = [], [], [], [], []
    for i, (code, (label, color)) in enumerate(TRIMESTERS.items()):
        left, top = lefts[i % 2], tops[i // 2]
        bottom_row = i >= 2
        grids.append({"left": left, "top": top, "width": "38%", "height": "30%"})
        titles.append({"text": f"Care Entry: {label}", "left": left, "top": top if top != 60 else 30,
                       "textStyle": {"fontSize": 13, "fontWeight": "bold"}})
        x_axes.append({"type": "category", "data": dates, "gridIndex": i,
                       "axisLabel": {"show": bottom_row, "interval": 23, "formatter": YEAR_ONLY}})
        y_axes.append({"type": "value", "gridIndex": i, "scale": True, "name": "% of Adult Black Births" if i % 2 == 0 else "",
                       "nameLocation": "middle", "nameGap": 48, "axisLabel": {"formatter": "{value}%"},
                       "splitLine": {"lineStyle": {"type": "dashed", "opacity": 0.3}}})
        series.append({"name": "Monthly", "type": "line", "xAxisIndex": i, "yAxisIndex": i, "showSymbol": False,
                       "data": rounded(shares[code]), "lineStyle": {"width": 1.5, "color": color, "opacity": 0.3},
                       "itemStyle": {"color": color}, "tooltip": {"valueFormatter": PCT_FORMAT}})
        series.append({"name": "12-Mo Trend", "type": "line", "xAxisIndex": i, "yAxisIndex": i, "showSymbol": False,
                       "data": rounded(trend(shares[code])), "lineStyle": {"width": 3, "color": color},
                       "itemStyle": {"color": color}, "tooltip": {"valueFormatter": PCT_FORMAT}})
    # the second-row titles sit just above their panels
    titles[2]["top"] = titles[3]["top"] = "51%"

    options = {
        "tooltip": {"trigger": "axis"},
        "toolbox": {"show": True, "left": "right", "top": "top",
                    "feature": {"dataView": {"readOnly": True}, "saveAsImage": {}}},
        "title": titles, "grid": grids, "xAxis": x_axes, "yAxis": y_axes, "series": series,
    }
    st_echarts(options=options, height="620px", key=CHART_KEY)

    yearly = yearly_shares(black, [])
    first, last = yearly.index[0], yearly.index[-1]
    peak = yearly['1'].idxmax()
    st.info(
        f"**Early prenatal care for Black mothers improved, then slipped back.** The share starting care in the "
        f"1st trimester rose from {yearly.loc[first, '1']:.1f}% in {first} to {yearly.loc[peak, '1']:.1f}% in "
        f"{peak}, then fell to {yearly.loc[last, '1']:.1f}% in {last}. Mothers with no prenatal care went from "
        f"{yearly.loc[first, '4']:.1f}% to {yearly.loc[last, '4']:.1f}%.",
        icon="💡"
    )

    with st.expander("About this chart"):
        st.markdown(
            "Each panel shows the share of births to adult (18+) Black mothers in the US whose prenatal care "
            "began in that trimester, or who had none. The faint line is each month; the bold line is a 12-month "
            "average centered on that month, which filters out seasonal ups and downs, so it starts and ends "
            "six months in. Each panel has its own scale.\n\n"
            "Births where the start of care wasn't recorded are left out, so the four panels add up to 100% "
            "each month. Hover over a panel to see its values."
        )


def render_first_trimester_by_race_chart(prenatal):
    """ draws the smoothed share of adult mothers starting care in the 1st trimester, by race

    Parameters
    ----------
    prenatal : DataFrame
        output of load_national_prenatal()

    Returns
    -------
    None.
    """

    first_tri = monthly_shares(prenatal, ['race_label'])['1'].unstack()
    dates = month_labels(first_tri.index)

    # title from the notebook
    st.markdown("**Smoothed 10-Year Trend in 1st Trimester Prenatal Care Entry by Race (18+, 2014–2024)**  \n"
                "United States, 12-month rolling average")

    # Black mothers' line drawn thicker, as in the notebook
    series = []
    for race in RACE_LABELS.values():
        is_black = race == BLACK
        series.append({
            "name": race, "type": "line", "showSymbol": False, "z": 3 if is_black else 2,
            "data": rounded(trend(first_tri[race])),
            "lineStyle": {"width": 3.5 if is_black else 2, "opacity": 1 if is_black else 0.75,
                          "color": RACE_COLORS[race]},
            "itemStyle": {"color": RACE_COLORS[race]},
        })

    options = {
        "tooltip": {"trigger": "axis", "valueFormatter": PCT_FORMAT},
        "legend": {"data": list(RACE_LABELS.values()), "top": 0, "left": "center"},
        "toolbox": {"show": True, "left": "left", "top": "top",
                    "feature": {"dataView": {"readOnly": True}, "saveAsImage": {}}},
        "grid": {"left": 70, "right": 30, "top": 70, "bottom": 50},
        "xAxis": {"type": "category", "data": dates, "name": "Timeline (Year)", "nameLocation": "middle",
                  "nameGap": 30, "axisLabel": {"interval": 11, "formatter": YEAR_ONLY}},
        "yAxis": {"type": "value", "min": 45, "max": 90, "name": "% Receiving 1st Trimester Care",
                  "nameLocation": "middle", "nameGap": 45, "axisLabel": {"formatter": "{value}%"},
                  "splitLine": {"lineStyle": {"type": "dashed", "opacity": 0.3}}},
        "series": series,
    }
    st_echarts(options=options, height="460px", key=CHART_KEY)

    yearly = yearly_shares(prenatal, ['race_label'])['1'].unstack()
    first, last = yearly.index[0], yearly.index[-1]
    st.info(
        f"**Black mothers are less likely than White or Asian mothers to start prenatal care early.** In {last}, "
        f"{yearly.loc[last, BLACK]:.1f}% of adult Black mothers began care in the 1st trimester, compared with "
        f"{yearly.loc[last, 'White']:.1f}% of White and {yearly.loc[last, 'Asian']:.1f}% of Asian mothers. "
        f"For Black mothers, that's below both {yearly[BLACK].idxmax()} ({yearly[BLACK].max():.1f}%) and {first} "
        f"({yearly.loc[first, BLACK]:.1f}%).",
        icon="💡"
    )

    with st.expander("About this chart"):
        st.markdown(
            "Each line shows the share of births to adult (18+) mothers in the US where prenatal care began in "
            "the 1st trimester (months 1–3), by the mother's race. Each point is a 12-month average centered on "
            "that month, so the lines start and end six months in. Births where the start of care wasn't "
            "recorded are left out. NHOPI is Native Hawaiian or Other Pacific Islander; AIAN is American Indian "
            "or Alaska Native.\n\n"
            "Hover over the chart to see every group's value. Click a group in the legend to hide or show it."
        )
