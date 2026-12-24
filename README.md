# AI-Assisted Financial & Executive Analytics App

**Live App:** [Launch Interactive Demo](https://blocksane-ai-financial-analyst.streamlit.app/)

An end-to-end, **$0-cost AI analytics web application** built with **Python**, **Streamlit**, and the **Google Gemini API** (`google-genai`). Designed for finance and business analysts, it transforms unstructured multi-year financial PDFs (10-Ks, earnings releases, board decks) into structured KPI tables, interactive charts, and fact-checked executive Q&A.

---

## Business Problem & Impact

Analysts routinely spend 3+ hours per week manually pulling historical revenue, margin, and risk figures out of dense PDF filings—while generic chatbots create compliance risk by hallucinating numbers. This tool solves both problems:

* **Automated Structured Extraction:** Uses Gemini structured JSON output to parse multi-period financial tables (Revenue, Operating Income, Gross Margin %) directly into a verified Pandas DataFrame, executive KPI cards, charts, and a one-click CSV download.
* **Strict Page-Level Citations:** Indexes uploaded PDFs with explicit `[Page X]` markers and enforces system-level grounding rules so every claim cites its exact source page.
* **Built-In Hallucination Guard:** Explicitly refuses to guess or extrapolate missing figures (responding `"Not found in the provided document."`), validated via a one-click test prompt inside the app.
* **Zero-Friction Recruiter Demo:** Ships with a pre-loaded FY2022–FY2026 corporate financial summary alongside custom PDF upload support.

---

## Architecture

```text
Financial PDF (10-K / Earnings Release) or Built-In 5-Year Sample
   │
   ▼  Page-Level Ingestion (pypdf)
      Extracts text with explicit [Page X] boundary markers
   │
   ├──► Tab 1: Structured KPI Pipeline (Gemini JSON Mode -> Pandas)
   │    Generates YoY KPI metrics, interactive bar charts, & CSV export
   │
   └──► Tab 2: Grounded Analyst Q&A (Gemini API + Strict System Rules)
        Enforces inline [Page X] citations & blocks ungrounded hallucinations
```

---

## Tech Stack & Security Hygiene ($0 Cost)

* **Frontend & Cloud Hosting:** Streamlit Community Cloud
* **LLM Engine:** Google Gemini API (Free Tier via Google AI Studio)
* **Data & Document Processing:** Python (`pandas`, `pypdf`, `google-genai`)
* **Credential Management:** API keys are strictly isolated in Streamlit's encrypted Secrets vault (`st.secrets`) and never hardcoded in source control.
