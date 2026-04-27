# 🤖 OmniAgent: Multi-Step Agentic Workflow Engine

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Framework](https://img.shields.io/badge/Framework-LangGraph-orange.svg)](https://github.com/langchain-ai/langgraph)
[![Model](https://img.shields.io/badge/Model-Gemini%202.5%20Flash-violet.svg)](https://ai.google.dev/)

Created by **[namdaza](https://github.com/namdaza)**, **OmniAgent** is a state-of-the-art personal productivity agent that automates complex multi-step workflows. Unlike simple chatbots that only answer questions, OmniAgent thinks, reasons, utilizes tools, integrates with external systems, and persists state—improving personal efficiency by **5x to 10x**.

---

## 💡 The Vision & System Design

Modern AI has shifted from **Chat-centric AI** to **Agentic Workflows**. OmniAgent is designed using advanced System Design principles in AI:

1. **Stateful Graph Execution:** Built on top of **LangGraph**, providing deterministic yet adaptive AI workflows with robust cycle/loop support.
2. **Tool Augmentation:** The agent interacts dynamically with tools (Knowledge Bases, CRMs, local services).
3. **Data Persistence:** Operational logs are captured via **SQLAlchemy (SQLite)** for seamless auditing.

### Workflow Architecture
```mermaid
graph TD
    A[Trigger Workflow] --> B[Fetch Emails]
    B --> C[Analyze Intent via Gemini]
    C -->|Spam| D[Archive Instantly]
    C -->|Billing| E[Query KB & Draft Reply]
    C -->|Partnership| F[Store CRM & Create Draft]
    D & E & F --> G[(Local DB Persistence)]
    G --> H{More Emails?}
    H -->|Yes| B
    H -->|No| I[End Workflow]
```

---

## 🛠️ Tech Stack

- **Core Framework:** LangGraph
- **LLM Engine:** Google Gemini API (`langchain-google-genai`)
- **Web Frontend:** Streamlit
- **Persistence:** SQLAlchemy / SQLite
- **Configuration:** Python Dotenv

---

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.10+
- A Google AI Studio API Key ([Get one here](https://aistudio.google.com/))

### 2. Installation
Clone the repository and install the dependencies:
```bash
git clone https://github.com/namdaza/OmniAgent.git
cd OmniAgent
pip install -r requirements.txt
```

### 3. Setup Environment Variables
Create a `.env` file from the example:
```bash
cp .env.example .env
```
Open `.env` and fill in your details:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```
*Note: Never commit your real `.env` file to GitHub!*

### 4. Running the Dashboard
```bash
streamlit run main.py
```

---

## 🌟 How it Boosts Productivity
- **Zero Ingestion Latency:** Automated screening saves hours filtering spam.
- **Context-Aware Replies:** Ensures billing and support inquiries receive standardized solutions using the internal Knowledge Base.
- **CRM Integration:** Prevents dropped leads by logging everything immediately.

Enjoy your automated life! Feel free to fork or open issues! ⭐
