"""Aggregate Community Insights for the Jewel of Justice dashboard."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]

PUBLIC_DATA = (
    ROOT / "data" / "community_insights" / "aggregates.json"
)

REVIEW_DATA = (
    ROOT / "private_data" / "aggregates_review.json"
)

LABEL_MAP = {
    "Like": "What participants liked",
    "Wish": "What participants wished for",
    "What_If": "Suggestions for the future",
    "Share": "Additional reflections",
}


@st.cache_data(show_spinner="Loading Community Insights...")
def read_community_data(path, modified_time):
    data = json.loads(
        Path(path).read_text(encoding="utf-8")
    )

    if data.get("schema_version") != 2:
        raise ValueError("Unsupported aggregate schema.")

    return data


@st.fragment
def render_community_insights_tab():

    st.subheader(
        "Community Workshop Insights",
        divider="violet"
    )

    st.write(
        "Explore survey engagement, participant characteristics, "
        "and feedback from the Year 1 and Year 2 "
        "Jewel of Justice workshops."
    )

    # Public deployment uses approved aggregate data only.
    # Private review data is available for local testing.
    is_preview = (
        os.getenv("COMMUNITY_INSIGHTS_PREVIEW") == "1"
    )

    path = REVIEW_DATA if is_preview else PUBLIC_DATA

    if not path.is_file():
        st.info(
            "Community Insights data is unavailable "
            "in this environment."
        )
        return

    try:
        data = read_community_data(
            str(path),
            path.stat().st_mtime_ns
        )

        if not is_preview and (
            data.get("release_status") != "approved"
        ):
            st.warning(
                "Community Insights is awaiting release approval."
            )
            return

    except (OSError, ValueError):
        st.error("Unable to load Community Insights.")
        return

    if is_preview:
        st.warning(
            "PRIVATE RESEARCH PREVIEW — "
            "Aggregate statistics awaiting disclosure review."
        )

    st.caption(
        "Survey records are not necessarily unique "
        "participants or verified workshop attendance."
    )

    period = st.selectbox(
        "Explore survey period",
        ["Both years", "Year 1", "Year 2"],
        index=0,
        key="community_period"
    )

    selected_data = data["periods"][period]

    counts = {
        row["Year"]: row["Survey records"]
        for row in data["survey_counts"]
    }

    y1 = counts.get("Year 1", 0)
    y2 = counts.get("Year 2", 0)

    m1, m2, m3 = st.columns(3)

    m1.metric("Year 1 records", f"{y1:,}")
    m2.metric("Year 2 records", f"{y2:,}")

    m3.metric(
        "Records in selection",
        f"{selected_data['survey_records']:,}"
    )

    st.caption(
        "Counts represent submitted survey records. "
        "A person may have submitted more than one survey."
    )

    overview, feedback, demographics = st.tabs([
        "Overview",
        "Feedback completion",
        "Participant characteristics"
    ])

    # OVERVIEW
    with overview:

        st.subheader("Survey submissions across years")

        chart_df = pd.DataFrame({
            "Year": ["Year 1", "Year 2"],
            "Survey records": [y1, y2]
        }).set_index("Year")

        st.bar_chart(chart_df, height=310)

        st.info(
            "Survey submission totals are not attendance counts. "
            "Workshop frequency and opportunities to respond "
            "may differ between years."
        )

    # FEEDBACK COMPLETION
    with feedback:

        st.subheader(
            "How often were feedback questions answered?"
        )

        completion = pd.DataFrame(
            selected_data["feedback_completion"]
        )

        st.caption(
            "Completion rate = nonblank responses divided "
            "by survey records. This does not measure sentiment."
        )

        if completion.empty:
            st.info(
                "No feedback statistics are available "
                "for this selection."
            )

        else:

            completion["Question"] = (
                completion["Question"].map(LABEL_MAP)
            )

            plot = completion.pivot(
                index="Question",
                columns="Year",
                values="Completion (%)"
            )

            st.bar_chart(plot, height=340)

            with st.expander("View completion summary table"):

                st.dataframe(
                    completion.rename(columns={
                        "Answered": "Nonblank responses",
                        "Total": "Survey records"
                    }),
                    width="stretch",
                    hide_index=True
                )

    # PARTICIPANT CHARACTERISTICS
    with demographics:

        st.subheader("Participant characteristics")

        characteristics = selected_data["characteristics"]

        selected = st.selectbox(
            "Choose a characteristic",
            list(characteristics),
            key="community_characteristic"
        )

        details = characteristics[selected]

        if not is_preview and (
            details.get("status") != "approved"
        ):
            st.info(
                "This breakdown is not approved "
                "for public reporting."
            )

        else:

            summary = pd.DataFrame(details["records"])

            if summary.empty:

                st.info(
                    "No statistics are available "
                    "for this selection."
                )

            else:

                summary = summary.sort_values(
                    "Survey records",
                    ascending=False
                )

                st.bar_chart(
                    summary.set_index("Category"),
                    height=400,
                    horizontal=True
                )

                with st.expander("View summary table"):

                    st.dataframe(
                        summary,
                        width="stretch",
                        hide_index=True
                    )

                st.caption(
                    "Counts represent survey submissions, "
                    "not necessarily unique participants."
                )

    st.divider()

    st.caption(
        "Community Insights uses aggregate statistics. "
        "Individual feedback text and survey records "
        "are not displayed."
    )
