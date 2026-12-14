"""Nigeria's Health Budget Dashboard — application entry point."""

from __future__ import annotations

import streamlit as st

st.set_page_config(
    page_title="Nigeria's Health Budget Dashboard",
    layout="wide",
    initial_sidebar_state="expanded",
)

from src import ui  # noqa: E402
from views import (  # noqa: E402
    allocation,
    benchmarks,
    distribution,
    execution,
    methodology,
    overview,
    real_value,
    states,
)

ui.inject_css()
ui.sidebar_brand()

navigation = st.navigation(
    {
        "Analysis": [
            st.Page(overview.render, title="Overview", url_path="overview", default=True),
            st.Page(allocation.render, title="Federal allocations", url_path="allocation"),
            st.Page(execution.render, title="Budget execution", url_path="execution"),
            st.Page(distribution.render, title="Agencies and programmes", url_path="distribution"),
            st.Page(states.render, title="States and spending", url_path="states"),
            st.Page(real_value.render, title="Real spending", url_path="real-value"),
            st.Page(benchmarks.render, title="International comparison", url_path="benchmarks"),
        ],
        "Reference": [
            st.Page(methodology.render, title="Data and methodology", url_path="methodology"),
        ],
    }
)

navigation.run()
