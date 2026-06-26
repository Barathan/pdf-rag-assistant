import io
import os
import time

import streamlit as st
from dotenv import load_dotenv

# ── Page config MUST be first Streamlit call ──────────────────────────────────
st.set_page_config(
    page_title="PDF RAG Assistant",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Inject custom CSS immediately so the page is never "blank" ────────────────
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

    /* ── Reset & base ── */
    html, body, [data-testid="stAppViewContainer"] {
        font-family: 'Inter', sans-serif;
        background: #f5f7fa;
        color: #1a202c;
    }

    [data-testid="stSidebar"] {
        background: #ffffff !important;
        border-right: 1px solid #e2e8f0;
    }

    [data-testid="stSidebar"] * { color: #2d3748 !important; }

    /* ── Hero header ── */
    .hero-header {
        background: linear-gradient(135deg, #ebf4ff 0%, #f0ebff 50%, #ffeef8 100%);
        border: 1px solid #c3dafe;
        border-radius: 16px;
        padding: 32px 36px;
        margin-bottom: 28px;
        position: relative;
        overflow: hidden;
    }
    .hero-header::before {
        content: '';
        position: absolute;
        top: -60px; right: -60px;
        width: 220px; height: 220px;
        background: radial-gradient(circle, rgba(99,102,241,0.12) 0%, transparent 70%);
        border-radius: 50%;
    }
    .hero-title {
        font-size: 2.1rem;
        font-weight: 700;
        background: linear-gradient(90deg, #3182ce, #7c3aed, #db2777);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin: 0 0 6px 0;
        line-height: 1.2;
    }
    .hero-subtitle {
        font-size: 0.95rem;
        color: #718096;
        margin: 0;
    }

    /* ── Stat cards ── */
    .stat-row { display: flex; gap: 14px; margin-bottom: 24px; flex-wrap: wrap; }
    .stat-card {
        flex: 1;
        min-width: 140px;
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 18px 20px;
        position: relative;
        overflow: hidden;
        transition: border-color 0.2s, box-shadow 0.2s;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06);
    }
    .stat-card:hover { border-color: #a0aec0; box-shadow: 0 4px 12px rgba(0,0,0,0.08); }
    .stat-card .accent-bar {
        position: absolute; top: 0; left: 0; right: 0; height: 3px;
        border-radius: 12px 12px 0 0;
    }
    .stat-card .label {
        font-size: 0.72rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #a0aec0;
        margin-bottom: 6px;
    }
    .stat-card .value {
        font-size: 2rem;
        font-weight: 700;
        line-height: 1;
        font-family: 'JetBrains Mono', monospace;
    }
    .stat-card .sub {
        font-size: 0.75rem;
        color: #cbd5e0;
        margin-top: 4px;
    }
    .blue  .accent-bar { background: linear-gradient(90deg, #3182ce, #63b3ed); }
    .blue  .value      { color: #3182ce; }
    .green .accent-bar { background: linear-gradient(90deg, #38a169, #68d391); }
    .green .value      { color: #38a169; }
    .purple .accent-bar{ background: linear-gradient(90deg, #7c3aed, #a78bfa); }
    .purple .value     { color: #7c3aed; }
    .pink  .accent-bar { background: linear-gradient(90deg, #db2777, #f472b6); }
    .pink  .value      { color: #db2777; }

    /* ── Method badge pills ── */
    .method-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.78rem;
        font-weight: 600;
        letter-spacing: 0.04em;
        text-transform: uppercase;
    }
    .badge-standard  { background:#ebf4ff; color:#2b6cb0; border:1px solid #bee3f8; }
    .badge-corrective{ background:#f0fff4; color:#276749; border:1px solid #9ae6b4; }
    .badge-fusion    { background:#faf5ff; color:#6b21a8; border:1px solid #d8b4fe; }

    /* ── Model info chip ── */
    .model-chip {
        display: inline-flex; align-items: center; gap: 8px;
        background: #f7fafc; border: 1px solid #e2e8f0;
        border-radius: 8px; padding: 8px 14px;
        font-size: 0.82rem; color: #718096;
        margin-bottom: 20px;
    }
    .model-chip .dot {
        width: 8px; height: 8px; border-radius: 50%;
        background: #38a169;
        box-shadow: 0 0 6px rgba(56,161,105,0.5);
    }
    .model-chip strong { color: #2d3748; }

    /* ── Answer card ── */
    .answer-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-left: 4px solid #3182ce;
        border-radius: 12px;
        padding: 24px 26px;
        margin: 16px 0;
        line-height: 1.75;
        color: #2d3748;
        box-shadow: 0 1px 4px rgba(0,0,0,0.06);
    }

    /* ── Diagnostic cards ── */
    .diag-card {
        background: #f7fafc;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 16px 18px;
        margin-top: 12px;
    }
    .diag-tag {
        font-size: 0.7rem; font-weight: 700;
        text-transform: uppercase; letter-spacing: 0.1em;
        color: #3182ce; margin-bottom: 8px;
    }

    /* ── Query chip list ── */
    .query-chip {
        display: inline-block;
        background: #ebf4ff;
        border: 1px solid #bee3f8;
        border-radius: 20px;
        padding: 5px 14px;
        font-size: 0.8rem;
        color: #2b6cb0;
        margin: 4px 4px 4px 0;
    }

    /* ── History items ── */
    .history-item {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 14px 16px;
        margin-bottom: 10px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }
    .history-q { font-size: 0.85rem; color: #4a5568; margin-bottom: 6px; }
    .history-a { font-size: 0.82rem; color: #718096; }
    .history-meta {
        display: flex; gap: 10px; margin-top: 8px;
        font-size: 0.72rem; color: #a0aec0;
    }

    /* ── Progress bar override ── */
    .stProgress > div > div { background: linear-gradient(90deg,#3182ce,#7c3aed); border-radius: 4px; }

    /* ── Loader overlay ── */
    .loader-wrap {
        text-align: center; padding: 48px 0;
    }
    .loader-spinner {
        width: 48px; height: 48px;
        border: 4px solid #e2e8f0;
        border-top-color: #3182ce;
        border-radius: 50%;
        animation: spin 0.9s linear infinite;
        margin: 0 auto 18px;
    }
    @keyframes spin { to { transform: rotate(360deg); } }
    .loader-text { color: #718096; font-size: 0.9rem; }

    /* ── Streamlit widget tweaks ── */
    .stTextInput > div > div { background: #ffffff !important; border-color: #e2e8f0 !important; border-radius: 10px !important; }
    .stTextInput input { color: #1a202c !important; }
    .stRadio label { color: #4a5568 !important; }
    .stFileUploader { background: #ffffff !important; border: 2px dashed #e2e8f0 !important; border-radius: 12px !important; }
    div[data-testid="stExpander"] { background: #ffffff; border: 1px solid #e2e8f0; border-radius: 10px; }
    .stAlert { border-radius: 10px !important; }

    /* ── Section label ── */
    .section-label {
        font-size: 0.72rem; font-weight: 700;
        text-transform: uppercase; letter-spacing: 0.1em;
        color: #a0aec0; margin-bottom: 12px;
    }

    /* ── Scrollbar ── */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: #f5f7fa; }
    ::-webkit-scrollbar-thumb { background: #cbd5e0; border-radius: 4px; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Env / LangSmith ──────────────────────────────────────────────────────────
load_dotenv()

LANGCHAIN_API_KEY = os.getenv("LANGCHAIN_API_KEY")
OPENAI_API_KEY    = os.getenv("OPENAI_API_KEY")
LANGCHAIN_PROJECT = os.getenv("LANGCHAIN_PROJECT", "pdf-rag-assistant")
MODEL_NAME        = "gpt-3.5-turbo"

langsmith_enabled = bool(LANGCHAIN_API_KEY and OPENAI_API_KEY)
if langsmith_enabled:
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    os.environ["LANGCHAIN_ENDPOINT"]   = "https://api.smith.langchain.com"
    os.environ["LANGCHAIN_API_KEY"]    = LANGCHAIN_API_KEY
    os.environ["LANGCHAIN_PROJECT"]    = LANGCHAIN_PROJECT

# ── Deferred heavy imports (shown with a loader) ──────────────────────────────
_imports_placeholder = st.empty()

with _imports_placeholder.container():
    st.markdown(
        """
        <div class="loader-wrap">
            <div class="loader-spinner"></div>
            <div class="loader-text">Loading AI components…</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

import pypdf
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_community.vectorstores import FAISS
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import ChatOpenAI

_imports_placeholder.empty()   # clear loader once imports are done

# ── Session-state defaults ────────────────────────────────────────────────────
for key, default in {
    "questions_asked":  0,
    "questions_answered": 0,
    "total_tokens_est": 0,
    "history":          [],
    "method_counts":    {"Standard RAG": 0, "Corrective RAG": 0, "RAG Fusion": 0},
    "active_pdf":       None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# ── Shared helpers ────────────────────────────────────────────────────────────
def format_docs(docs: list[Document]) -> str:
    return "\n\n".join(doc.page_content for doc in docs)

ANSWER_PROMPT = ChatPromptTemplate.from_template(
    "Use the following context to answer the question as accurately as possible. "
    "If the answer cannot be found in the context, say so clearly.\n\n"
    "Context:\n{context}\n\n"
    "Question: {question}"
)

METHOD_ICONS = {"Standard RAG": "⚡", "Corrective RAG": "🔍", "RAG Fusion": "🔀"}
METHOD_COLORS = {"Standard RAG": "blue", "Corrective RAG": "green", "RAG Fusion": "purple"}
BADGE_CLASS = {
    "Standard RAG": "badge-standard",
    "Corrective RAG": "badge-corrective",
    "RAG Fusion": "badge-fusion",
}
LEFT_BORDER = {"Standard RAG": "#63b3ed", "Corrective RAG": "#68d391", "RAG Fusion": "#b794f4"}

# ── RAG Method 1: Standard RAG ────────────────────────────────────────────────
def standard_rag(question: str, retriever, llm) -> dict:
    chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | ANSWER_PROMPT
        | llm
        | StrOutputParser()
    )
    answer = chain.invoke(question)
    return {"answer": answer, "method": "Standard RAG", "meta": {}}


# ── RAG Method 2: Corrective RAG (CRAG) ──────────────────────────────────────
def corrective_rag(question: str, retriever, llm) -> dict:
    docs = retriever.invoke(question)
    grader_prompt = ChatPromptTemplate.from_messages([
        ("system",
         "You are a relevance grader. Decide whether a retrieved document is useful for "
         "answering the user's question. Reply with ONLY the word 'yes' or 'no'."),
        ("human", "Document:\n{document}\n\nQuestion: {question}"),
    ])
    grader = grader_prompt | llm | StrOutputParser()

    relevant, irrelevant = [], []
    for doc in docs:
        verdict = grader.invoke({"document": doc.page_content[:800], "question": question})
        (relevant if "yes" in verdict.lower() else irrelevant).append(doc)

    relevance_ratio  = len(relevant) / max(len(docs), 1)
    needs_web_search = relevance_ratio < 0.5
    web_context      = ""
    web_search_ok    = False

    if needs_web_search:
        try:
            web_context   = DuckDuckGoSearchRun().run(question)
            web_search_ok = bool(web_context.strip())
        except Exception:
            web_context = ""

    context_parts = []
    if relevant:
        context_parts.append("--- Relevant PDF context ---\n" + format_docs(relevant))
    if web_search_ok:
        context_parts.append("--- Web search results ---\n" + web_context)
    if not context_parts:
        context_parts.append(format_docs(docs))

    context = "\n\n".join(context_parts)
    answer  = (ANSWER_PROMPT | llm | StrOutputParser()).invoke(
        {"context": context, "question": question}
    )
    return {
        "answer": answer,
        "method": "Corrective RAG",
        "meta": {
            "total_retrieved":  len(docs),
            "relevant_docs":    len(relevant),
            "irrelevant_docs":  len(irrelevant),
            "relevance_ratio":  relevance_ratio,
            "web_search_used":  web_search_ok,
            "web_search_tried": needs_web_search,
        },
    }


# ── RAG Method 3: RAG Fusion ──────────────────────────────────────────────────
def _reciprocal_rank_fusion(result_sets: list[list[Document]], k: int = 60) -> list[Document]:
    scores: dict[str, dict] = {}
    for ranked_list in result_sets:
        for rank, doc in enumerate(ranked_list):
            key = doc.page_content[:200]
            if key not in scores:
                scores[key] = {"doc": doc, "score": 0.0}
            scores[key]["score"] += 1.0 / (k + rank + 1)
    return [v["doc"] for v in sorted(scores.values(), key=lambda x: x["score"], reverse=True)]


def rag_fusion(question: str, retriever, llm, num_sub_queries: int = 3) -> dict:
    query_gen_prompt = ChatPromptTemplate.from_messages([
        ("system",
         f"Generate exactly {num_sub_queries} alternative phrasings of the user's question "
         "to maximise document retrieval diversity. "
         "Output ONE query per line, no numbers, bullets, or extra text."),
        ("human", "{question}"),
    ])
    raw = (query_gen_prompt | llm | StrOutputParser()).invoke({"question": question})
    sub_queries = [q.strip() for q in raw.strip().splitlines() if q.strip()][:num_sub_queries]
    all_queries = [question] + sub_queries

    result_sets = [retriever.invoke(q) for q in all_queries]
    fused_docs  = _reciprocal_rank_fusion(result_sets)[:6]

    context = format_docs(fused_docs)
    answer  = (ANSWER_PROMPT | llm | StrOutputParser()).invoke(
        {"context": context, "question": question}
    )
    return {
        "answer": answer,
        "method": "RAG Fusion",
        "meta": {
            "queries":            all_queries,
            "docs_before_fusion": sum(len(r) for r in result_sets),
            "docs_after_fusion":  len(fused_docs),
        },
    }


# ── Build FAISS index ─────────────────────────────────────────────────────────
def build_retriever(file_bytes: bytes, file_name: str):
    reader = pypdf.PdfReader(io.BytesIO(file_bytes))
    pages  = [
        Document(
            page_content=page.extract_text() or "",
            metadata={"source": file_name, "page": i},
        )
        for i, page in enumerate(reader.pages)
    ]
    all_text = "".join(p.page_content for p in pages).strip()
    if not all_text:
        return None, 0

    splitter     = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks       = splitter.split_documents(pages)
    embeddings   = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    vector_store = FAISS.from_documents(chunks, embeddings)
    return vector_store.as_retriever(search_kwargs={"k": 4}), len(reader.pages)


# ═══════════════════════════════════════════════════════════════════════════════
#  HERO HEADER
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown(
    """
    <div class="hero-header">
        <div class="hero-title">📄 PDF RAG Assistant</div>
        <div class="hero-subtitle">
            Upload a PDF · Choose a retrieval strategy · Ask anything about its content
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ═══════════════════════════════════════════════════════════════════════════════
#  DASHBOARD STATS ROW
# ═══════════════════════════════════════════════════════════════════════════════
most_used = max(st.session_state["method_counts"], key=st.session_state["method_counts"].get)
most_used_icon = METHOD_ICONS.get(most_used, "—")

st.markdown(
    f"""
    <div class="stat-row">
        <div class="stat-card blue">
            <div class="accent-bar"></div>
            <div class="label">Questions Asked</div>
            <div class="value">{st.session_state['questions_asked']}</div>
            <div class="sub">this session</div>
        </div>
        <div class="stat-card green">
            <div class="accent-bar"></div>
            <div class="label">Answered</div>
            <div class="value">{st.session_state['questions_answered']}</div>
            <div class="sub">successfully</div>
        </div>
        <div class="stat-card purple">
            <div class="accent-bar"></div>
            <div class="label">Errors</div>
            <div class="value">{st.session_state['questions_asked'] - st.session_state['questions_answered']}</div>
            <div class="sub">failed queries</div>
        </div>
        <div class="stat-card pink">
            <div class="accent-bar"></div>
            <div class="label">Fav Method</div>
            <div class="value" style="font-size:1.3rem;margin-top:4px;">{most_used_icon}</div>
            <div class="sub">{most_used if st.session_state['questions_asked'] > 0 else 'none yet'}</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Method usage mini-bar ──
if st.session_state["questions_answered"] > 0:
    total = max(st.session_state["questions_answered"], 1)
    cols  = st.columns(3)
    for col, (method, icon) in zip(
        cols,
        [("Standard RAG", "⚡"), ("Corrective RAG", "🔍"), ("RAG Fusion", "🔀")],
    ):
        cnt = st.session_state["method_counts"][method]
        with col:
            st.markdown(
                f'<div class="section-label">{icon} {method}</div>',
                unsafe_allow_html=True,
            )
            st.progress(cnt / total, text=f"{cnt} uses")

# ═══════════════════════════════════════════════════════════════════════════════
#  SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## 📂 Upload PDF")
    uploaded_file = st.file_uploader("Choose a PDF file", type=["pdf"])

    st.markdown("---")

    # Model info chip
    st.markdown("## 🤖 Model")
    st.markdown(
        f"""
        <div class="model-chip">
            <div class="dot"></div>
            <div>LLM: <strong>{MODEL_NAME}</strong></div>
        </div>
        <div class="model-chip" style="margin-top:6px;">
            <div class="dot" style="background:#b794f4;box-shadow:0 0 6px #b794f4;"></div>
            <div>Embeddings: <strong>all-MiniLM-L6-v2</strong></div>
        </div>
        <div class="model-chip" style="margin-top:6px;">
            <div class="dot" style="background:#f687b3;box-shadow:0 0 6px #f687b3;"></div>
            <div>Vector DB: <strong>FAISS</strong></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("---")
    st.markdown("## 🧠 RAG Strategy")
    rag_method = st.radio(
        "Choose method",
        ["Standard RAG", "Corrective RAG", "RAG Fusion"],
        help=(
            "**⚡ Standard RAG** — retrieve top-k chunks, generate.\n\n"
            "**🔍 Corrective RAG** — grades each chunk; falls back to web search "
            "when PDF lacks the answer.\n\n"
            "**🔀 RAG Fusion** — generates query variants, retrieves for each, "
            "re-ranks with RRF."
        ),
    )
    col_a, col_b = st.columns(2)
    col_a.metric("Standard",   st.session_state["method_counts"]["Standard RAG"])
    col_b.metric("Corrective", st.session_state["method_counts"]["Corrective RAG"])
    st.metric("RAG Fusion", st.session_state["method_counts"]["RAG Fusion"])

    st.markdown("---")
    ls_status = "🟢 LangSmith ON" if langsmith_enabled else "⚪ LangSmith OFF"
    st.markdown(f"**{ls_status}**")
    if langsmith_enabled:
        st.caption(f"Project: `{LANGCHAIN_PROJECT}`")
    else:
        st.caption("Set `LANGCHAIN_API_KEY` to enable tracing")

    st.markdown("---")
    if st.button("🗑️ Clear Session Stats", use_container_width=True):
        st.session_state["questions_asked"]    = 0
        st.session_state["questions_answered"] = 0
        st.session_state["history"]            = []
        st.session_state["method_counts"]      = {"Standard RAG": 0, "Corrective RAG": 0, "RAG Fusion": 0}
        st.rerun()

# ═══════════════════════════════════════════════════════════════════════════════
#  PROCESS PDF → Build retriever
# ═══════════════════════════════════════════════════════════════════════════════
if uploaded_file is not None:
    if st.session_state.get("pdf_name") != uploaded_file.name:
        st.session_state.pop("retriever", None)
        st.session_state["pdf_name"] = uploaded_file.name

        progress_placeholder = st.empty()
        with progress_placeholder.container():
            st.markdown(
                """
                <div class="loader-wrap">
                    <div class="loader-spinner"></div>
                    <div class="loader-text">Extracting text & building vector index…</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            pbar = st.progress(0, text="Reading PDF pages…")
            time.sleep(0.2)
            pbar.progress(20, text="Splitting into chunks…")
            time.sleep(0.2)

            retriever, page_count = build_retriever(uploaded_file.read(), uploaded_file.name)

            pbar.progress(90, text="Finalising index…")
            time.sleep(0.1)
            pbar.progress(100, text="Done!")

        progress_placeholder.empty()

        if retriever is None:
            st.error(
                "⚠️ No text could be extracted. "
                "This may be a scanned PDF — please upload a text-based PDF."
            )
        else:
            st.session_state["retriever"]   = retriever
            st.session_state["active_pdf"]  = uploaded_file.name
            st.session_state["page_count"]  = page_count
            st.success(
                f"✅ **{uploaded_file.name}** indexed — {page_count} pages ready to query."
            )

# ═══════════════════════════════════════════════════════════════════════════════
#  QUERY AREA
# ═══════════════════════════════════════════════════════════════════════════════
retriever_ready = "retriever" in st.session_state

if retriever_ready:
    active_pdf = st.session_state.get("active_pdf", "")
    pg_count   = st.session_state.get("page_count", "?")
    st.markdown(
        f"""
        <div class="model-chip" style="margin-bottom:18px;">
            <div class="dot"></div>
            <div>Active PDF: <strong>{active_pdf}</strong> &nbsp;·&nbsp; {pg_count} pages</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

question = st.text_input(
    "💬 Ask a question about your PDF",
    placeholder="e.g. What are the main findings?" if retriever_ready else "Upload a PDF first…",
    disabled=not retriever_ready,
)

# ═══════════════════════════════════════════════════════════════════════════════
#  RUN QUERY
# ═══════════════════════════════════════════════════════════════════════════════
if question and retriever_ready:
    st.session_state["questions_asked"] += 1

    llm = ChatOpenAI(model=MODEL_NAME, temperature=0, openai_api_key=OPENAI_API_KEY)

    # Animated loader while running
    run_placeholder = st.empty()
    with run_placeholder.container():
        icon = METHOD_ICONS.get(rag_method, "🤔")
        st.markdown(
            f"""
            <div class="loader-wrap">
                <div class="loader-spinner"></div>
                <div class="loader-text">{icon} Running <strong>{rag_method}</strong>…</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    try:
        if rag_method == "Standard RAG":
            result = standard_rag(question, st.session_state["retriever"], llm)
        elif rag_method == "Corrective RAG":
            result = corrective_rag(question, st.session_state["retriever"], llm)
        else:
            result = rag_fusion(question, st.session_state["retriever"], llm)

        run_placeholder.empty()

        st.session_state["questions_answered"] += 1
        st.session_state["method_counts"][rag_method] += 1
        st.session_state["history"].insert(
            0,
            {
                "question": question,
                "answer":   result["answer"],
                "method":   rag_method,
                "meta":     result.get("meta", {}),
            },
        )

        # ── Answer ──
        icon   = METHOD_ICONS[rag_method]
        border = LEFT_BORDER[rag_method]
        badge  = BADGE_CLASS[rag_method]

        st.markdown(
            f"""
            <div style="display:flex;align-items:center;gap:12px;margin-bottom:8px;">
                <span class="method-badge {badge}">{icon} {rag_method}</span>
                <span style="color:#4a5568;font-size:0.8rem;">Model: {MODEL_NAME}</span>
            </div>
            <div class="answer-card" style="border-left-color:{border};">
                {result['answer']}
            </div>
            """,
            unsafe_allow_html=True,
        )

        # ── Diagnostics ──
        meta = result.get("meta", {})

        if rag_method == "Corrective RAG" and meta:
            with st.expander("🔎 Corrective RAG diagnostics", expanded=True):
                c1, c2, c3 = st.columns(3)
                c1.metric("Chunks retrieved",  meta["total_retrieved"])
                c2.metric("✅ Relevant",        meta["relevant_docs"])
                c3.metric("❌ Irrelevant",      meta["irrelevant_docs"])

                rel_pct = meta["relevance_ratio"] * 100
                st.progress(meta["relevance_ratio"], text=f"Relevance score: {rel_pct:.0f}%")

                if meta["web_search_tried"]:
                    if meta["web_search_used"]:
                        st.info("🌐 PDF relevance was low — DuckDuckGo results were blended in.")
                    else:
                        st.warning("🌐 Web search attempted but returned no results.")
                else:
                    st.success("📄 PDF context was sufficiently relevant — no web search needed.")

        elif rag_method == "RAG Fusion" and meta:
            with st.expander("🔀 RAG Fusion diagnostics", expanded=True):
                c1, c2 = st.columns(2)
                c1.metric("Queries used",            len(meta["queries"]))
                c2.metric("Chunks after RRF fusion", meta["docs_after_fusion"])

                st.markdown("**Generated query variants:**")
                chips = ""
                for i, q in enumerate(meta["queries"]):
                    label = "🎯 original" if i == 0 else f"🔸 variant {i}"
                    chips += f'<span class="query-chip">{label}: {q}</span>'
                st.markdown(chips, unsafe_allow_html=True)

        if langsmith_enabled:
            st.caption("🔍 Trace logged → https://smith.langchain.com")

    except Exception as exc:
        run_placeholder.empty()
        st.error(f"❌ Error: {exc}")

# ═══════════════════════════════════════════════════════════════════════════════
#  HISTORY
# ═══════════════════════════════════════════════════════════════════════════════
if st.session_state["history"]:
    st.markdown("---")
    st.markdown('<div class="section-label">📜 Session History</div>', unsafe_allow_html=True)

    for i, item in enumerate(st.session_state["history"][:10]):
        icon   = METHOD_ICONS.get(item["method"], "•")
        badge  = BADGE_CLASS.get(item["method"], "")
        answer_preview = item["answer"][:180] + ("…" if len(item["answer"]) > 180 else "")
        st.markdown(
            f"""
            <div class="history-item">
                <div class="history-q">❓ {item['question']}</div>
                <div class="history-a">{answer_preview}</div>
                <div class="history-meta">
                    <span class="method-badge {badge}" style="padding:2px 8px;font-size:0.68rem;">{icon} {item['method']}</span>
                    <span>#{st.session_state['questions_answered'] - i}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <div style="text-align:center;padding:32px 0 16px;color:#a0aec0;font-size:0.78rem;">
        Powered by &nbsp;
        <strong style="color:#718096;">LangChain</strong> ·
        <strong style="color:#718096;">HuggingFace</strong> ·
        <strong style="color:#718096;">OpenAI</strong> ·
        <strong style="color:#718096;">FAISS</strong>
    </div>
    """,
    unsafe_allow_html=True,
)