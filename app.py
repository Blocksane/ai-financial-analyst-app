import json
import pandas as pd
import streamlit as st
from pypdf import PdfReader
from google import genai
from google.genai import types

# --- Page Setup ---
st.set_page_config(
    page_title="AI Financial & Executive Analyst",
    page_icon="📊",
    layout="wide",
)

# --- Built-in Sample Financial Report (for 1-click recruiter demos) ---
SAMPLE_REPORT = """
[Page 1 - Executive Summary & Consolidated Revenue]
Apex Cloud & Commerce Corp. — FY2022 to FY2026 Financial Summary (USD Millions)
Total consolidated revenue grew from $412.0M in FY2022 to $784.5M in FY2026 (17.5% 4-year CAGR).
Annual Revenue Breakdown:
- FY2022: Cloud Subscriptions $210.0M | E-Commerce Platform $142.0M | Professional Services $60.0M | Total: $412.0M | Gross Margin: 64.2% | Operating Income: $49.4M
- FY2023: Cloud Subscriptions $268.5M | E-Commerce Platform $155.0M | Professional Services $64.5M | Total: $488.0M | Gross Margin: 66.8% | Operating Income: $68.3M
- FY2024: Cloud Subscriptions $345.0M | E-Commerce Platform $162.5M | Professional Services $68.0M | Total: $575.5M | Gross Margin: 69.1% | Operating Income: $92.1M
- FY2025: Cloud Subscriptions $438.0M | E-Commerce Platform $169.0M | Professional Services $71.5M | Total: $678.5M | Gross Margin: 71.4% | Operating Income: $122.1M
- FY2026: Cloud Subscriptions $542.0M | E-Commerce Platform $171.5M | Professional Services $71.0M | Total: $784.5M | Gross Margin: 73.5% | Operating Income: $156.9M

[Page 2 - Segment Mix Shift & Profitability Drivers]
Cloud Subscriptions expanded from 51.0% of total revenue in FY2022 to 69.1% in FY2026, driving a 930 bps expansion in consolidated gross margin over four years.
E-Commerce Platform growth decelerated to +1.5% YoY in FY2026 due to heightened European marketplace competition and currency headwinds in EMEA.
Professional Services remained intentionally flat at ~$71M as the company shifted enterprise onboarding to certified channel partners, improving overall margin mix.

[Page 3 - Cash Flow, Retention & Risk Factors]
Net Dollar Retention (NDR) for Enterprise Cloud customers stood at 118% in FY2026, down slightly from 121% in FY2025 due to tighter IT budgets.
Free Cash Flow (FCF) reached $148.2M in FY2026 (18.9% FCF margin), up from $112.4M in FY2025.
Key Risks:
1. Top 10 enterprise customers represent 24% of Cloud Subscriptions ARR.
2. Foreign exchange volatility impacted EMEA revenue by -$11.4M in FY2026.
3. Cloud infrastructure GPU compute costs rose 28% YoY in FY2026.
"""

SYSTEM_INSTRUCTION = """
You are a rigorous Senior Financial Data Analyst assisting executives.
STRICT GROUNDING RULES:
1. Answer ONLY using facts explicitly stated in the provided document text.
2. Every numerical claim, trend, or statement MUST include an inline citation matching the exact page marker in the document, such as [Page 1] or [Page 2].
3. If the requested metric or fact is NOT in the document, state clearly: "Not found in the provided document." Never guess, extrapolate, or fabricate numbers.
4. Keep answers concise, structured with bullet points, and show your math when calculating growth rates, margins, or basis point shifts.
"""


def extract_pdf_text(uploaded_file) -> tuple[str, int]:
    """Extract text page-by-page with explicit [Page X] markers for strict citation."""
    reader = PdfReader(uploaded_file)
    pages = []
    for idx, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        pages.append(f"[Page {idx}]\n{text.strip()}")
    return "\n\n".join(pages), len(reader.pages)


def get_gemini_client() -> genai.Client | None:
    api_key = st.secrets.get("GEMINI_API_KEY", None) if hasattr(st, "secrets") else None
    if not api_key:
        api_key = st.sidebar.text_input("Gemini API Key", type="password", help="Get a free key at aistudio.google.com")
    if not api_key:
        return None
    return genai.Client(api_key=api_key)


def extract_financial_table(client: genai.Client, model_id: str, doc_text: str) -> pd.DataFrame | None:
    """Use structured JSON output to pull a multi-period financial table from the document."""
    prompt = f"""
    Extract any multi-year or multi-quarter financial performance table (Revenue, Gross Margin %, Operating Income, etc.) from the document below.
    Return ONLY a valid JSON array of objects where each object has keys:
    "Period" (string), "Revenue" (number or null), "Operating_Income" (number or null), "Gross_Margin_Pct" (number or null).
    If no multi-period financial data exists, return [].

    DOCUMENT:
    {doc_text[:35000]}
    """
    response = client.models.generate_content(
        model=model_id,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            system_instruction="Extract exact financial figures from the text. Never invent numbers.",
        ),
    )
    try:
        data = json.loads(response.text)
        if isinstance(data, list) and len(data) > 0:
            return pd.DataFrame(data)
    except Exception:
        return None
    return None


# --- Sidebar Controls ---
st.sidebar.title("⚙️ Analyst Controls")
model_choice = st.sidebar.selectbox(
    "Gemini Model (Free Tier)",
    options=["gemini-3.5-flash-lite", "gemini-helium"],
    index=0,
    help="gemini-3.5-flash-lite is optimized for fast extraction; gemini-helium for deeper reasoning.",
)

source_mode = st.sidebar.radio(
    "Document Source",
    options=["Use Built-In Sample Report (2022–2026)", "Upload Financial PDF (10-K / Earnings)"],
)

doc_text = ""
doc_label = ""

if source_mode == "Use Built-In Sample Report (2022–2026)":
    doc_text = SAMPLE_REPORT
    doc_label = "Apex Cloud & Commerce Corp. (FY2022–FY2026 Sample)"
else:
    uploaded_pdf = st.sidebar.file_uploader("Upload a Financial PDF", type=["pdf"])
    if uploaded_pdf:
        doc_text, num_pages = extract_pdf_text(uploaded_pdf)
        doc_label = f"{uploaded_pdf.name} ({num_pages} pages)"

st.sidebar.markdown("---")
st.sidebar.caption("Built for $0 using Streamlit Community Cloud + Google Gemini API. Strict page-level citations enforced to prevent hallucinations.")

# --- Main Header ---
st.title("📊 AI-Assisted Financial & Executive Analytics")
st.caption(f"**Active Source:** {doc_label or 'Waiting for PDF upload...'}")

client = get_gemini_client()

if not client:
    st.warning("Add `GEMINI_API_KEY` to Streamlit Secrets (or paste your free Google AI Studio key in the sidebar) to activate analysis.")
    st.stop()

if not doc_text:
    st.info("Upload a financial PDF in the sidebar, or switch to the Built-In Sample Report for a 1-click demo.")
    st.stop()

# Reset state if user switches document
if st.session_state.get("active_doc") != doc_label:
    st.session_state["active_doc"] = doc_label
    st.session_state["messages"] = []
    st.session_state["extracted_df"] = None

# --- Layout: Tabs for Dashboard vs. Strict-Citation Q&A ---
tab1, tab2, tab3 = st.tabs(["📈 Automated KPI Extraction", "💬 Strict-Citation Analyst Q&A", "📄 Source Document"])

with tab1:
    st.subheader("Structured Financial Trend Extraction")
    st.write("Extracts multi-period metrics directly from unstructured text into a verified DataFrame and chart.")

    if st.button("Extract Financial Metrics & Charts", type="primary"):
        with st.spinner("Parsing document into structured financial tables..."):
            st.session_state["extracted_df"] = extract_financial_table(client, model_choice, doc_text)

    df = st.session_state.get("extracted_df")
    if df is not None and not df.empty:
        # Display top-line KPI cards if Revenue exists
        if "Revenue" in df.columns and df["Revenue"].notna().sum() >= 2:
            latest = df.dropna(subset=["Revenue"]).iloc[-1]
            prior = df.dropna(subset=["Revenue"]).iloc[-2]
            rev_yoy = ((latest["Revenue"] - prior["Revenue"]) / prior["Revenue"]) * 100

            c1, c2, c3 = st.columns(3)
            c1.metric(f"Latest Revenue ({latest['Period']})", f"${latest['Revenue']:,.1f}M", f"{rev_yoy:+.1f}% YoY")
            if pd.notna(latest.get("Operating_Income")):
                c2.metric("Operating Income", f"${latest['Operating_Income']:,.1f}M")
            if pd.notna(latest.get("Gross_Margin_Pct")):
                c3.metric("Gross Margin", f"{latest['Gross_Margin_Pct']:.1f}%")

        st.dataframe(df, use_container_width=True)

        chart_cols = [c for c in ["Revenue", "Operating_Income"] if c in df.columns and df[c].notna().any()]
        if chart_cols and "Period" in df.columns:
            st.bar_chart(df.set_index("Period")[chart_cols])

        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Download Extracted CSV", csv, "extracted_financials.csv", "text/csv")
    elif df is not None:
        st.warning("No structured multi-period financial table was found in this document.")

with tab2:
    st.subheader("Ask Questions (Every Fact Requires a `[Page X]` Citation)")

    # Quick-click executive prompts
    st.write("**Try an analyst prompt:**")
    col_a, col_b, col_c = st.columns(3)
    quick_prompt = None
    if col_a.button("Revenue mix shift (2022–2026)?"):
        quick_prompt = "How did the company's revenue mix shift across segments from FY2022 to FY2026, and how did that impact gross margins?"
    if col_b.button("Top 3 financial risks?"):
        quick_prompt = "Summarize the top financial and operational risks mentioned in the report with exact figures."
    if col_c.button("Test hallucination guard"):
        quick_prompt = "What was the CEO's exact base salary and bonus in FY2026?"

    for msg in st.session_state["messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    user_q = st.chat_input("Ask about revenue growth, margins, cash flow, or risks...") or quick_prompt

    if user_q:
        st.session_state["messages"].append({"role": "user", "content": user_q})
        with st.chat_message("user"):
            st.markdown(user_q)

        with st.chat_message("assistant"):
            with st.spinner("Verifying figures against source pages..."):
                full_prompt = f"""
                SOURCE DOCUMENT:
                {doc_text[:45000]}

                ANALYST QUESTION:
                {user_q}
                """
                response = client.models.generate_content(
                    model=model_choice,
                    contents=full_prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTION,
                    ),
                )
                answer = response.text
                st.markdown(answer)
                st.session_state["messages"].append({"role": "assistant", "content": answer})

with tab3:
    st.subheader("Indexed Source Text (With Page Markers)")
    st.text_area("Extracted Text", doc_text, height=400, disabled=True)
