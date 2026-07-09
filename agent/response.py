import streamlit as st

from agent.tools import ToolResponse


def render(response: ToolResponse):

    if not response.success:

        st.error(response.error)

        return

    st.success(response.message)

    if response.dataframe is not None:

        st.dataframe(
            response.dataframe,
            width='stretch',
        )

    if response.figure is not None:

        st.plotly_chart(
            response.figure,
            width='stretch',
        )