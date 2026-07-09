# ⚡ Smart Meter AI Analytics Agent

An AI-powered analytics assistant for DISCOM Smart Meter and Consumer Intelligence data. The application enables business users to query operational and consumer datasets using natural language, eliminating the need for SQL or Excel.

## Features

* 🤖 Natural language query understanding using **Groq + LangChain**
* 📊 Interactive visualizations with **Plotly**
* 📈 Built-in analytics engine powered by **Pandas**
* 🧠 Automatic dataset schema detection
* ⚙️ Structured execution using an **LLM → Dispatcher → Tools** architecture
* 💬 ChatGPT-style interface built with **Streamlit**

## Tech Stack

* **Frontend:** Streamlit
* **LLM:** Groq
* **Framework:** LangChain
* **Data Processing:** Pandas
* **Visualization:** Plotly
* **Validation:** Pydantic

## Project Structure

```text
smart-meter-ai-agent/
│
├── app.py
├── data/
├── agent/
├── core/
├── requirements.txt
└── README.md
```

## Supported Queries

* Consumer type distribution
* Top N feeders/divisions
* Circle-wise consumer counts
* Solar consumer analytics
* Missing GPS coordinates
* Survey statistics
* Filtering and ranking operations

## Run Locally

```bash
# Create environment
conda create -n smartmeter python=3.11 -y
conda activate smartmeter

# Install dependencies
pip install -r requirements.txt

# Start the application
streamlit run app.py
```

## Architecture

```text
User
   │
   ▼
Streamlit
   │
   ▼
Groq + LangChain
   │
   ▼
AgentPlan
   │
   ▼
Dispatcher
   │
   ├── Analytics Tool
   └── Visualization Tool
   │
   ▼
ToolResponse
   │
   ▼
Streamlit UI
```


