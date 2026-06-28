import streamlit as st
import time
import re
from pathlib import Path


st.set_page_config(
    page_title="DocMind – PDF Intelligence",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Session state defaults ─────────────────────────────────────────────────────
defaults = {
    "chat_history_raw": [],
    "chat_display":     [],
    "pdf_loaded":       False,
    "chain":            None,
    "doc_stats":        {},
    "activity_log":     [],
    "total_tokens":     0,
    "pdf_name":         ""
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ── CSS ────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

/* ── Palette ── */
:root {
    --navy:    #0D1B2A;
    --slate:   #1B2D40;
    --slate2:  #243447;
    --cyan:    #00D4FF;
    --cyan-dim:#005f73;
    --white:   #E8F4FD;
    --grey:    #8CA0B5;
    --success: #22d3a0;
    --warning: #f59e0b;
}

/* ── Base ── */
html, body, [data-testid="stAppViewContainer"] {
    background-color: var(--navy) !important;
    color: var(--white) !important;
    font-family: 'Inter', sans-serif !important;
}
[data-testid="stSidebar"] {
    background-color: var(--slate) !important;
    border-right: 1px solid var(--slate2) !important;
}
[data-testid="stSidebar"] * { color: var(--white) !important; }

/* ── Hide Streamlit chrome ── */
#MainMenu, footer {
    visibility: hidden;
}

/* Ensure Streamlit header is visible */
header[data-testid="stHeader"] {
    visibility: visible !important;
    display: block !important;
}

/* Keep header visible so Streamlit's sidebar toggle appears */
[data-testid="stToolbar"] {
    visibility: visible;
}

/* ── Top banner ── */
.top-banner {
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 18px 0 10px 0;
    border-bottom: 1px solid var(--slate2);
    margin-bottom: 20px;
}
.top-banner .logo-glow {
    width: 44px; height: 44px;
    background: radial-gradient(circle, #00d4ff44, transparent 70%);
    border: 1.5px solid var(--cyan);
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 22px;
    animation: pulse 2.5s ease-in-out infinite;
    flex-shrink: 0;
}
@keyframes pulse {
    0%,100% { box-shadow: 0 0 0 0 #00d4ff33; }
    50%      { box-shadow: 0 0 0 10px transparent; }
}
.top-banner h1 {
    font-size: 1.55rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.5px !important;
    margin: 0 !important; padding: 0 !important;
    color: var(--white) !important;
}
.top-banner .subtitle {
    font-size: 0.75rem;
    color: var(--grey);
    margin: 3px 0 0 0;
}

/* ── Chat bubbles ── */
.chat-wrapper {
    display: flex;
    flex-direction: column;
    gap: 16px;
    padding-bottom: 10px;
}
.msg-row { display: flex; gap: 12px; align-items: flex-start; }
.msg-row.human { flex-direction: row-reverse; }

.avatar {
    width: 34px; height: 34px; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 15px; flex-shrink: 0;
}
.avatar-ai   { background: linear-gradient(135deg, var(--cyan-dim), #003d4f); border: 1px solid var(--cyan); }
.avatar-user { background: linear-gradient(135deg, #3b2f6b, #5b3fc7); border: 1px solid #7c5cfc; }

.bubble {
    max-width: 78%;
    padding: 12px 16px;
    border-radius: 16px;
    font-size: 0.88rem;
    line-height: 1.65;
    white-space: pre-wrap;
    word-break: break-word;
}
.bubble-ai {
    background: var(--slate);
    border: 1px solid var(--slate2);
    border-top-left-radius: 4px;
    font-family: 'JetBrains Mono', monospace;
    color: var(--white);
}
.bubble-user {
    background: linear-gradient(135deg, #3b2f6b88, #5b3fc733);
    border: 1px solid #7c5cfc55;
    border-top-right-radius: 4px;
    color: var(--white);
    text-align: right;
}
.msg-time {
    font-size: 0.65rem;
    color: var(--grey);
    margin-top: 4px;
    text-align: right;
}

/* ── Input ── */
.stTextInput > div > div > input {
    background: var(--slate2) !important;
    border: 1px solid var(--slate2) !important;
    border-radius: 12px !important;
    color: var(--white) !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.9rem !important;
    padding: 12px 16px !important;
    transition: border-color 0.2s;
}
.stTextInput > div > div > input:focus {
    border-color: var(--cyan) !important;
    box-shadow: 0 0 0 3px #00d4ff18 !important;
}
.stTextInput > div > div > input::placeholder { color: var(--grey) !important; }

/* ── Buttons (general) ── */
.stButton > button {
    background: linear-gradient(135deg, #00859f, var(--cyan)) !important;
    color: #0D1B2A !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    transition: opacity 0.2s, transform 0.1s !important;
}
.stButton > button:hover { opacity: 0.88 !important; transform: translateY(-1px) !important; }
.stButton > button:active { transform: translateY(0) !important; }

/* ── Stat cards ── */
.stat-card {
    background: var(--slate2);
    border: 1px solid #243447cc;
    border-radius: 12px;
    padding: 14px 16px;
    margin-bottom: 10px;
}
.stat-label {
    font-size: 0.68rem;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    color: var(--grey);
    margin-bottom: 4px;
}
.stat-value {
    font-size: 1.5rem;
    font-weight: 700;
    color: var(--cyan);
    font-family: 'JetBrains Mono', monospace;
}
.stat-sub {
    font-size: 0.7rem;
    color: var(--grey);
    margin-top: 2px;
}

/* ── Activity feed ── */
.activity-item {
    display: flex;
    gap: 10px;
    align-items: flex-start;
    padding: 8px 0;
    border-bottom: 1px solid var(--slate2);
    font-size: 0.75rem;
    color: var(--grey);
}
.activity-dot {
    width: 8px; height: 8px;
    border-radius: 50%;
    margin-top: 4px;
    flex-shrink: 0;
}
.dot-cyan    { background: var(--cyan); }
.dot-success { background: var(--success); }
.dot-warning { background: var(--warning); }

/* ── Sidebar labels ── */
.sidebar-label {
    font-size: 0.68rem;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    color: var(--cyan);
    margin-bottom: 10px;
    font-weight: 600;
}

/* ── File uploader ── */
[data-testid="stFileUploader"] {
    background: var(--slate2) !important;
    border: 1.5px dashed var(--cyan-dim) !important;
    border-radius: 12px !important;
    padding: 10px !important;
}
[data-testid="stFileUploader"] * { color: var(--grey) !important; }

/* ── Progress bar ── */
.stProgress > div > div > div > div {
    background: linear-gradient(90deg, var(--cyan-dim), var(--cyan)) !important;
}

/* ── Scrollable chat ── */
.scroll-area {
    max-height: 60vh;
    overflow-y: auto;
    padding-right: 6px;
    scrollbar-width: thin;
    scrollbar-color: var(--slate2) transparent;
}
.scroll-area::-webkit-scrollbar { width: 5px; }
.scroll-area::-webkit-scrollbar-thumb { background: var(--slate2); border-radius: 10px; }

/* ── Empty state ── */
.empty-state {
    text-align: center;
    padding: 48px 20px;
    color: var(--grey);
}
.empty-state .icon { font-size: 2.8rem; margin-bottom: 12px; }
.empty-state p {
    font-size: 0.82rem;
    line-height: 1.7;
    max-width: 320px;
    margin: 0 auto;
}
</style>
""", unsafe_allow_html=True)


# ── Backend: load chain ────────────────────────────────────────────────────────
def load_chain(pdf_path: str):
    from langchain_openai import ChatOpenAI, OpenAIEmbeddings
    from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
    from langchain_community.document_loaders import PyPDFLoader
    from langchain_core.messages import HumanMessage, AIMessage
    from langchain_core.runnables import RunnableLambda
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    from langchain_community.vectorstores import FAISS
    from langchain_core.output_parsers import StrOutputParser
    from operator import itemgetter
    from dotenv import load_dotenv
    load_dotenv()

    llm = ChatOpenAI(
        model="nvidia/nemotron-3-nano-30b-a3b:free",
        base_url="https://openrouter.ai/api/v1",
    )
    parser = StrOutputParser()

    loader = PyPDFLoader(pdf_path)
    docs   = loader.load()

    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=180)
    chunks   = splitter.split_documents(docs)

    embedding_model = OpenAIEmbeddings(
        model="openai/text-embedding-3-small",
        base_url="https://openrouter.ai/api/v1",
    )
    vs        = FAISS.from_documents(chunks, embedding_model)
    retriever = vs.as_retriever(search_type="similarity", search_kwargs={"k": 10})

    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a helpful AI assistant that answers questions strictly based on the content of an uploaded PDF document.
Rules you must follow:
- Use ONLY the information in the "Context" section below to answer. Do not use outside knowledge.
- If the answer is not present in the context, say "I couldn't find that information in the document" instead of guessing.
- Keep answers clear and concise. Use bullet points or short paragraphs where helpful.
- If the user's question is ambiguous or could refer to multiple parts of the document, ask a clarifying question instead of assuming.
- Do not mention "context" or "chunks" to the user — just answer naturally as if you've read the document.

Context from the PDF:
{context}
        """),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{query}"),
    ])

    def format_docs(retrieved):
        return "\n\n".join(doc.page_content for doc in retrieved)

    build_context = {
        "context":      itemgetter("query") | retriever | RunnableLambda(format_docs),
        "query":        itemgetter("query"),
        "chat_history": itemgetter("chat_history"),
    }

    final_chain = build_context | prompt | llm | parser
    stats = {"pages": len(docs)}
    return final_chain, stats


# ── Helpers ────────────────────────────────────────────────────────────────────
def add_activity(text: str, dot: str = "dot-cyan"):
    ts = time.strftime("%H:%M:%S")
    st.session_state.activity_log.insert(0, {"text": text, "dot": dot, "ts": ts})
    st.session_state.activity_log = st.session_state.activity_log[:12]

def estimate_tokens(text: str) -> int:
    return max(1, len(text.split()) * 4 // 3)

def render_chat():
    if not st.session_state.chat_display:
        st.markdown("""
        <div class="empty-state">
            <div class="icon">📄</div>
            <p>Upload a PDF in the sidebar and start asking questions.<br>
            I'll answer strictly from the document's content.</p>
        </div>
        """, unsafe_allow_html=True)
        return

    parts = ['<div class="chat-wrapper">']
    for role, text, ts in st.session_state.chat_display:
        safe_text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        if role == "ai":
            parts.append(f"""
            <div class="msg-row ai">
                <div class="avatar avatar-ai">🧠</div>
                <div>
                    <div class="bubble bubble-ai">{safe_text}</div>
                    <div class="msg-time">{ts}</div>
                </div>
            </div>""")
        else:
            parts.append(f"""
            <div class="msg-row human">
                <div class="avatar avatar-user">👤</div>
                <div>
                    <div class="bubble bubble-user">{safe_text}</div>
                    <div class="msg-time">{ts}</div>
                </div>
            </div>""")
    parts.append("</div>")
    st.markdown('<div class="scroll-area">' + "".join(parts) + "</div>",
                unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown('<div class="sidebar-label">📂 Document</div>', unsafe_allow_html=True)

    uploaded = st.file_uploader("Upload PDF", type=["pdf"], label_visibility="collapsed")

    if uploaded and (not st.session_state.pdf_loaded or uploaded.name != st.session_state.pdf_name):
        import tempfile
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded.name).suffix)
        tmp.write(uploaded.read())
        tmp.flush()
        tmp.close()

        with st.spinner(""):
            bar = st.progress(0, text="📖 Reading your PDF…")

            bar.progress(20, text="✂️ Breaking document into sections…")

            bar.progress(45, text="🧠 Processing PDF…")
            chain, stats = load_chain(tmp.name)

            bar.progress(100, text="✅ Ready to answer questions!")

            bar.empty()

        st.session_state.chain            = chain
        st.session_state.doc_stats        = stats
        st.session_state.pdf_loaded       = True
        st.session_state.pdf_name         = uploaded.name
        st.session_state.chat_history_raw = []
        st.session_state.chat_display     = []
        st.session_state.activity_log     = []
        st.session_state.total_tokens     = 0
        add_activity(f"Loaded '{uploaded.name}'", "dot-success")
        add_activity(f"{stats['pages']} pages indexed", "dot-cyan")
        st.success(f"✅ {uploaded.name} ready!")

    st.markdown("---")

    if st.session_state.pdf_loaded:
        s = st.session_state.doc_stats

        # ── Stats: pages + Q&A count only ──
        st.markdown('<div class="sidebar-label">📊 Document Stats</div>', unsafe_allow_html=True)

        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">Pages</div>
            <div class="stat-value">{s.get('pages', 0)}</div>
            <div class="stat-sub">total pages in document</div>
        </div>""", unsafe_allow_html=True)

        qa_count = len([x for x in st.session_state.chat_display if x[0] == "ai"])
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">Questions Asked</div>
            <div class="stat-value">{qa_count}</div>
            <div class="stat-sub">~{st.session_state.total_tokens:,} tokens used</div>
        </div>""", unsafe_allow_html=True)

        st.markdown("---")

        # ── Activity feed ──
        st.markdown('<div class="sidebar-label">⚡ Activity Feed</div>', unsafe_allow_html=True)
        if st.session_state.activity_log:
            feed_html = ""
            for item in st.session_state.activity_log:
                feed_html += f"""
                <div class="activity-item">
                    <div class="activity-dot {item['dot']}"></div>
                    <div>
                        <span style="color:#E8F4FD">{item['text']}</span><br/>
                        <span style="font-size:0.63rem">{item['ts']}</span>
                    </div>
                </div>"""
            st.markdown(feed_html, unsafe_allow_html=True)

        st.markdown("---")

        if st.button("🗑 Clear Conversation", use_container_width=True):
            st.session_state.chat_history_raw = []
            st.session_state.chat_display     = []
            st.session_state.total_tokens     = 0
            add_activity("Conversation cleared", "dot-warning")
            st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# MAIN AREA
# ══════════════════════════════════════════════════════════════════════════════

# ── Banner only ──
st.markdown("""
<div class="top-banner">
    <div class="logo-glow">🧠</div>
    <div>
        <h1>DocMind</h1>
        <p class="subtitle">AI-Powered PDF Intelligence · Ask anything, get grounded answers</p>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Analytics expander (shows after 2+ Q&A turns) ──
if len([x for x in st.session_state.chat_display if x[0] == "ai"]) >= 2:
    with st.expander("📈 Conversation Analytics", expanded=False):
        import plotly.graph_objects as go

        ai_msgs   = [x for x in st.session_state.chat_display if x[0] == "ai"]
        user_msgs = [x for x in st.session_state.chat_display if x[0] == "human"]
        ai_len    = [len(m[1].split()) for m in ai_msgs]
        usr_len   = [len(m[1].split()) for m in user_msgs]
        turns     = list(range(1, len(ai_msgs) + 1))

        col_a, col_b = st.columns(2)

        with col_a:
            fig1 = go.Figure()
            fig1.add_trace(go.Scatter(
                x=turns, y=ai_len, mode="lines+markers",
                name="AI response",
                line=dict(color="#00D4FF", width=2),
                marker=dict(size=7, color="#00D4FF"),
            ))
            fig1.add_trace(go.Scatter(
                x=turns[:len(usr_len)], y=usr_len, mode="lines+markers",
                name="Your question",
                line=dict(color="#7c5cfc", width=2, dash="dot"),
                marker=dict(size=7, color="#7c5cfc"),
            ))
            fig1.update_layout(
                title="Words per Turn",
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#8CA0B5", size=11),
                xaxis=dict(showgrid=False, color="#8CA0B5", title="Turn"),
                yaxis=dict(showgrid=True, gridcolor="#1B2D40", color="#8CA0B5", title="Words"),
                legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=10)),
                margin=dict(l=0, r=0, t=36, b=0), height=220,
            )
            st.plotly_chart(fig1, use_container_width=True)

        with col_b:
            fig2 = go.Figure(go.Pie(
                labels=["AI Responses", "Your Questions"],
                values=[sum(ai_len), sum(usr_len)],
                hole=0.55,
                marker=dict(colors=["#00D4FF", "#7c5cfc"]),
                textfont=dict(color="#E8F4FD", size=11),
            ))
            fig2.update_layout(
                title="Word Share",
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#8CA0B5", size=11),
                legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=10)),
                margin=dict(l=0, r=0, t=36, b=0), height=220,
                annotations=[dict(
                    text=f"{len(ai_msgs)}<br>turns",
                    x=0.5, y=0.5, font_size=13, font_color="#E8F4FD", showarrow=False,
                )],
            )
            st.plotly_chart(fig2, use_container_width=True)


# ── Chat display ──
render_chat()
st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)


# ── Input / prompt area ──
if not st.session_state.pdf_loaded:
    st.info("👈 Upload a PDF using the sidebar to get started.", icon="📂")

else:
    col_inp, col_btn = st.columns([8, 1])
    with col_inp:
        user_query = st.text_input(
            "query",
            placeholder="Ask anything about the document…",
            label_visibility="collapsed",
            key="query_input",
        )
    with col_btn:
        send = st.button("Send", use_container_width=True)

    if send and user_query.strip():
        from langchain_core.messages import HumanMessage, AIMessage

        ts = time.strftime("%I:%M %p")
        st.session_state.chat_display.append(("human", user_query, ts))
        add_activity(
            f"Q: {user_query[:40]}…" if len(user_query) > 40 else f"Q: {user_query}",
            "dot-cyan",
        )

        with st.spinner("Retrieving context and generating answer…"):
            result = st.session_state.chain.invoke({
                "query":        user_query,
                "chat_history": st.session_state.chat_history_raw,
            })

        st.session_state.chat_history_raw.extend([
            HumanMessage(content=user_query),
            AIMessage(content=result),
        ])
        ts2 = time.strftime("%I:%M %p")
        st.session_state.chat_display.append(("ai", result, ts2))
        st.session_state.total_tokens += estimate_tokens(user_query) + estimate_tokens(result)
        add_activity(f"Answered ({len(result.split())} words)", "dot-success")
        st.rerun()

    # ── Suggested prompts (shown before first message) ──
    if not st.session_state.chat_display:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(
            '<div class="sidebar-label" style="text-align:center">Try asking…</div>',
            unsafe_allow_html=True,
        )
        suggestions = [
            "📌 Summarise the main topics covered",
            "🔍 What are the key definitions?",
            "📋 List the important points from chapter 1",
            "❓ What questions does this document answer?",
        ]
        cols = st.columns(2)
        for i, sug in enumerate(suggestions):
            with cols[i % 2]:
                if st.button(sug, use_container_width=True, key=f"sug_{i}"):
                    from langchain_core.messages import HumanMessage, AIMessage
                    clean = re.sub(r"^[^\w]+", "", sug).strip()
                    ts    = time.strftime("%I:%M %p")
                    st.session_state.chat_display.append(("human", clean, ts))
                    with st.spinner("Thinking…"):
                        result = st.session_state.chain.invoke({
                            "query":        clean,
                            "chat_history": st.session_state.chat_history_raw,
                        })
                    st.session_state.chat_history_raw.extend([
                        HumanMessage(content=clean),
                        AIMessage(content=result),
                    ])
                    st.session_state.chat_display.append(("ai", result, time.strftime("%I:%M %p")))
                    st.session_state.total_tokens += estimate_tokens(clean) + estimate_tokens(result)
                    add_activity("Used suggested prompt", "dot-warning")
                    st.rerun()
