import streamlit as st

from core.analytics import AnalyticsEngine
from core.data_loader import DataLoader
from core.schema_detector import SchemaDetector

from agent.agent import SmartMeterAgent
from agent.dispatcher import Dispatcher
from agent.response import render

# ----------------------------------------------------
# PAGE CONFIG
# ----------------------------------------------------

st.set_page_config(
    page_title="Smart Meter AI Analytics Agent",
    page_icon="⚡",
    layout="wide",
)

st.title("⚡ Smart Meter AI Analytics Agent")

st.caption(
    "Natural Language Analytics for Smart Meter & Consumer Intelligence Data"
)

# ----------------------------------------------------
# LOAD DATA
# ----------------------------------------------------


@st.cache_data
def load():

    loader = DataLoader(
        "data/Worksheet in Agent Case Study.xlsm",
        "data/mi_data.xlsm",
    )

    df = loader.merge_data()

    # Convert object columns to string
    for col in df.columns:

        if df[col].dtype == "object":

            df[col] = df[col].astype(str)

    return df


df = load()

engine = AnalyticsEngine(df)

schema = SchemaDetector.detect_schema(df)

# ----------------------------------------------------
# CREATE AGENT
# ----------------------------------------------------

@st.cache_resource
def create_agent():
    return SmartMeterAgent()

@st.cache_resource
def create_dispatcher(df):
    return Dispatcher(df)

agent = create_agent()
dispatcher = create_dispatcher(df)

# ----------------------------------------------------
# SIDEBAR
# ----------------------------------------------------

with st.sidebar:

    st.header("📊 Dataset")

    st.metric(
        "Consumers",
        engine.total_records(),
    )

    st.metric(
        "Columns",
        len(engine.columns()),
    )

    st.metric(
        "Missing GPS",
        len(engine.filter_missing("latitude")),
    )

    st.divider()

    st.subheader("Available Columns")

    st.write(engine.columns())

# ----------------------------------------------------
# DATA PREVIEW
# ----------------------------------------------------

with st.expander("Merged Dataset"):

    st.dataframe(
        df.head(100),
        width='stretch',
        height=450,
    )

with st.expander("Detected Schema"):

    st.json(schema)

st.divider()

# ----------------------------------------------------
# CHAT
# ----------------------------------------------------

st.subheader("💬 AI Analytics Assistant")

if "messages" not in st.session_state:

    st.session_state.messages = []

# Display previous chat

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

# User Input

prompt = st.chat_input(
    "Ask anything about your datasets..."
)

if prompt:

    # -------------------------
    # Store user message
    # -------------------------

    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt,
        }
    )

    with st.chat_message("user"):

        st.markdown(prompt)

    # -------------------------
    # AI Execution Pipeline
    # -------------------------

    try:

        with st.spinner("🔄 Understanding your query..."):
            # Step 1: Parse intent
            plan = agent.invoke(prompt)

        with st.spinner("📊 Analyzing data..."):
            # Step 2: Execute analytics
            response = dispatcher.dispatch(plan)

        # Step 3: Display results
        with st.chat_message("assistant"):
            if response.success:
                st.success(response.message)
                
                # Display dataframe if available
                if response.dataframe is not None:
                    with st.spinner("📈 Rendering visualization..."):
                        st.dataframe(
                            response.dataframe,
                            width='stretch',
                            height=300,
                        )
                
                # Display figure if available
                if response.figure is not None:
                    with st.spinner("🎨 Generating chart..."):
                        st.plotly_chart(
                            response.figure,
                            width='stretch',
                        )
            else:
                st.error(response.error)

        # Store assistant reply
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": response.message,
            }
        )

    except Exception as e:

        with st.chat_message("assistant"):

            st.error(f"Error: {str(e)}")