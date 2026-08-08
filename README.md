# AlphaVest AI — Financial Research Assistant

AlphaVest AI is a professional, Streamlit-based Investment & Financial Research Assistant built using Python and LangChain. It automates financial advisory and analytical tasks, enabling conversational market news collection, single company research, multi-company side-by-side comparisons, PDF RAG query processing, deterministic financial math calculations, and direct report generation and emailing.

## 📊 System Architecture

```mermaid
graph TD
    User([User Prompt]) --> UI[Streamlit UI]
    UI --> Coordinator[Financial Coordinator]
    
    Coordinator --> Routing{Routing Layer}
    
    Routing -->|NEWS| News[News Agent]
    Routing -->|COMPANY_RESEARCH| Research[Research Agent]
    Routing -->|PDF_ANALYSIS| PDFAgent[PDF RAG Agent]
    Routing -->|MULTI_COMPANY_COMPARISON| Parallel[Parallel Research Workflow]
    Routing -->|FINANCIAL_CALCULATION| MathTool[Python Financial Calculator]
    Routing -->|REPORT_GENERATION| SeqWorkflow[Sequential Report Workflow]
    Routing -->|EMAIL_REPORT| EmailAgent[Email Agent]
    Routing -->|MEMORY| SQLite[SQLite Memory Agent]
    
    PDFAgent <--> Chroma[(ChromaDB RAG)]
    SQLite <--> DB[(SQLite DB)]
    
    Parallel -->|RunnableParallel| Research
    SeqWorkflow --> Research
    SeqWorkflow --> PDFAgent
    SeqWorkflow --> ReportAgent[Report Generator Agent]
    SeqWorkflow --> EmailAgent
    EmailAgent --> Gmail[Gmail API Sending]
```

---

## 🛠️ Tech Stack

- **Frontend:** Streamlit
- **Agent Framework:** LangChain & LangChain Community
- **Models:** OpenAI (GPT-4o), Anthropic (Claude-3.5-Sonnet), Google (Gemini-1.5-Flash)
- **Vector Database:** ChromaDB
- **Relational Storage:** SQLite
- **Math engine:** Deterministic Python formulas
- **Mailing service:** Google OAuth & Gmail API

---

## 📂 Folder Structure

```text
financial-research-assistant/
│
├── app.py                     # Main Streamlit App Entrypoint
├── requirements.txt           # Dependency specifications
├── .env.example               # Template environment settings
├── .gitignore                 # Excluded git resources
├── README.md                  # System Documentation
│
├── config/
│   ├── settings.py            # Central configurations & Model loaders
│   └── prompts.py             # Agent system prompt templates
│
├── models/
│   └── schemas.py             # Pydantic structured output models
│
├── tools/
│   ├── search_tool.py         # Tavily & DuckDuckGo Search engines
│   ├── wikipedia_tool.py      # Wikipedia query search wrapper
│   ├── financial_tools.py     # Deterministic CAGR, ROI, profit calculations
│   ├── pdf_tools.py           # PyPDF chunking and parsing text tools
│   ├── gmail_tool.py          # Google OAuth & Gmail sending utilities
│   └── drive_tool.py          # Optional Google Drive file uploader
│
├── memory/
│   ├── long_term_memory.py    # SQLite manager for history & profiles
│   └── vector_memory.py       # ChromaDB vector store wrapper
│
├── workflows/
│   ├── routing.py             # Intent coordinator classification rules
│   ├── parallel.py            # RunnableParallel company comparison execution
│   └── sequential.py          # Sequential reporting workflow pipeline
│
├── agents/
│   ├── coordinator.py         # Orchestration broker (entry query point)
│   ├── news_agent.py          # Market and stock news synthesis agent
│   ├── research_agent.py      # Wikipedia & search single company agent
│   ├── pdf_agent.py           # Document Q&A retriever auditor
│   ├── comparison_agent.py    # Comparative metrics analyzer agent
│   ├── report_agent.py        # Report synthesis generator agent
│   └── email_agent.py         # Client email preparer agent
│
├── ui/
│   ├── sidebar.py             # Sidebar uploads & Profile configurations
│   ├── chat.py                # Chat container formatting responses
│   ├── reports.py             # Historical report managers
│   └── components.py          # Reusable styled UI pieces
│
├── data/                      # Local data folders (Git Ignored)
│   ├── uploads/               # Stored raw client PDF filings
│   ├── generated_reports/     # Generated local markdown reports
│   ├── chroma/                # ChromaDB vector binary store
│   └── alphavest.db           # SQLite database
│
└── tests/                     # Automated Test Suites
    ├── test_financial_tools.py
    ├── test_memory.py
    ├── test_routing.py
    ├── test_pdf.py
    └── test_report_generation.py
```

---

## ⚙️ Installation & Setup

### 1. Prerequisite
Ensure you have **Python 3.11+** installed.

### 2. Setup Virtual Environment
```bash
# Clone the repository and navigate inside
cd eec\ llm\ fintech

# Create virtual environment
python3 -m venv .venv

# Activate environment
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Variables Configuration
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Fill in the configuration details inside `.env`:
- `LLM_PROVIDER`: Set to `openai` (default), `anthropic`, or `google`.
- Provide the API key for your chosen provider (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, or `GOOGLE_API_KEY`).
- `TAVILY_API_KEY`: *(Optional)* For advanced search. Defaults to DuckDuckGo search if omitted.
- `GMAIL_CLIENT_ID` / `GMAIL_CLIENT_SECRET`: *(Optional)* Required to authenticate and send emails via Google OAuth.

---

## 🔐 Google OAuth Configuration (Gmail & Drive)

To enable sending emails and uploading reports to Google Drive:
1. Go to the [Google Cloud Console](https://console.cloud.google.com/).
2. Create a new project.
3. Enable the **Gmail API** and **Google Drive API** in the API Library.
4. Go to **OAuth consent screen**, set user type to **External**, add your email as a **Test User**, and set scopes:
   - `../auth/gmail.send`
   - `../auth/drive.file`
5. Go to **Credentials**, click **Create Credentials** -> **OAuth client ID**.
6. Set application type to **Desktop app**.
7. Copy the client ID and client secret, and paste them in your `.env` file as `GMAIL_CLIENT_ID` and `GMAIL_CLIENT_SECRET`.
8. The first time you attempt to send an email, a browser window will open to authenticate your account and save `token.json` locally.

---

## 💻 Running the Application

Launch the Streamlit dashboard:
```bash
streamlit run app.py
```

---

## 🔍 How Core Workflows Work

### 1. Document RAG Ingestion
When you upload a PDF report in the sidebar and click **Index Document**:
- The file is saved to `data/uploads/`.
- Text is extracted page-by-page to keep track of page numbers in metadata.
- Text chunks are split via `RecursiveCharacterTextSplitter`.
- Embeddings are generated and saved to the ChromaDB `alphavest_documents` collection.
- Duplicate files are blocked automatically by verifying metadata index lists.

### 2. Conversational Intent Routing
The coordinator classifications parse natural language queries into 9 distinct intents:
- `NEWS`: Routes query to News Agent (DuckDuckGo/Tavily search + Synthesis).
- `COMPANY_RESEARCH`: Compiles company overview (Wikipedia + web search + preferences).
- `PDF_ANALYSIS`: Queries ChromaDB collection with vector matching, returning answers alongside page/document citations.
- `MULTI_COMPANY_COMPARISON`: Triggers parallel company research.
- `FINANCIAL_CALCULATION`: Routes to deterministic Python math calculation tools.
- `REPORT_GENERATION` & `EMAIL_REPORT`: Triggers report formatting sequential pipelines.
- `MEMORY`: Extract preferences and stores details in SQLite.

### 3. Parallel Research
If you compare companies (e.g., *"Compare Nvidia and AMD"*), the coordinator uses LangChain's **`RunnableParallel`** to query details for both companies concurrently, merges their metrics, and generates a comparison table.

### 4. Short & Long-Term Memory
- **Short-Term Memory:** Remembers pronouns (like "its competitors") by running a query rewrite LLM step using recent session message history.
- **Long-Term Memory:** SQLite database tracks investor profiles (risk, horizon, styles), chat logs, and generated report links.

---

## 🧪 Running Unit Tests

Run the automated test suite using `unittest`:
```bash
# Run all tests
python -m unittest discover -s tests

# Run specific test modules
python -m unittest tests/test_financial_tools.py
python -m unittest tests/test_memory.py
```

---

## 💡 Troubleshooting

- **ChromaDB or SQLite errors:** If databases get corrupted during active development, you can safely wipe and rebuild them by clicking **Clear Chat History** or running `rm -rf data/chroma/ data/*.db`.
- **Missing API Keys:** If no OpenAI API key is specified, the system will fall back to other configured keys. If no keys are found, it will fail gracefully and display a warning banner.
- **OAuth failures:** If Google redirects fail, ensure redirect URIs in GCP match port settings or remove `token.json` to trigger the login flow again.
