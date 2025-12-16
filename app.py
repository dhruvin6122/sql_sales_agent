import streamlit as st
import json
import pandas as pd
import plotly.express as px
import re
from sales_agent import get_langgraph_app

# =========================================================
# PAGE CONFIG & CSS
# =========================================================
st.set_page_config(
    page_title="Sales Analytics Pro",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Premium Glassmorphism & Cyberpunk-ish Aesthetic
st.markdown("""
<style>
    /* Google Font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Global Background - Deep Navy to Purple Gradient */
    .stApp {
        background: rgb(10,10,30);
        background: linear-gradient(160deg, #0f172a 0%, #1e1b4b 100%);
        color: #f8fafc;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: rgba(17, 24, 39, 0.7);
        backdrop-filter: blur(20px);
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    /* Input Box */
    .stChatInput > div {
        background-color: rgba(30, 41, 59, 0.6) !important;
        border: 1px solid rgba(99, 102, 241, 0.3) !important;
        border-radius: 20px !important;
        color: white !important;
    }
    
    /* Buttons */
    .stButton button {
        background: linear-gradient(to right, #6366f1, #8b5cf6);
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.2s ease-in-out;
    }
    .stButton button:hover {
        transform: scale(1.02);
        box-shadow: 0 0 15px rgba(99, 102, 241, 0.5);
    }

    /* Header */
    .main-header {
        font-weight: 800;
        background: -webkit-linear-gradient(left, #818cf8, #c084fc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3rem;
        margin-bottom: 0;
    }
    
    /* Metric Cards */
    div[data-testid="stMetricValue"] {
        font-size: 1.5rem !important;
        color: #c084fc !important;
    }
    
    /* Chat Bubbles */
    .stChatMessage {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 15px;
        margin-bottom: 10px;
        backdrop-filter: blur(10px);
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        transition: transform 0.2s;
    }
    .stChatMessage:hover {
        transform: translateX(5px);
        border-color: rgba(255, 255, 255, 0.1);
    }
    
    /* User Message Override */
    .stChatMessage[data-testid="stChatMessage"]:nth-child(odd) {
        background: linear-gradient(90deg, rgba(59, 130, 246, 0.1), rgba(37, 99, 235, 0.05));
        border-left: 4px solid #3b82f6;
    }
    /* Agent Message Override */
    .stChatMessage[data-testid="stChatMessage"]:nth-child(even) {
        background: linear-gradient(90deg, rgba(168, 85, 247, 0.1), rgba(126, 34, 206, 0.05));
        border-left: 4px solid #a855f7;
    }

    /* Dataframes */
    div[data-testid="stDataFrame"] {
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid rgba(255,255,255,0.1);
    }
</style>
""", unsafe_allow_html=True)

# =========================================================
# LOAD AGENT (CACHED)
# =========================================================
@st.cache_resource
def load_agent():
    return get_langgraph_app()

agent = load_agent()

# =========================================================
# SIDEBAR
# =========================================================
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/2083/2083256.png", width=60)
    st.markdown("## 📊 Sales Pro")
    st.caption("Enterprise Edition v2.0")
    st.markdown("---")
    
    with st.container():
        st.markdown("#### 🎯 Quick Actions")
        if st.button("Show Today's Sales"):
            st.session_state.quick_action = "Show today's sales"
        if st.button("Top Customers"):
            st.session_state.quick_action = "Who are the top customers?"
            
    st.markdown("---")
    st.markdown("#### ⚙️ Controls")
    if st.button("Clear History", type="secondary"):
        st.session_state.messages = []
        if "last_sql_query" in st.session_state:
            del st.session_state["last_sql_query"]
        st.rerun()

# =========================================================
# HEADER AREA
# =========================================================
col1, col2 = st.columns([0.8, 4])
with col1:
    st.image("https://cdn-icons-png.flaticon.com/512/5356/5356346.png", width=90)
with col2:
    st.markdown("<h1 class='main-header'>Sales Intelligence</h1>", unsafe_allow_html=True)
    st.markdown("#### 🤖 Your Autonomous Business Analyst")

st.markdown("---")

# =========================================================
# SESSION STATE
# =========================================================
if "messages" not in st.session_state:
    st.session_state.messages = []

# Handle Quick Actions
if "quick_action" in st.session_state and st.session_state.quick_action:
    user_input = st.session_state.quick_action
    del st.session_state.quick_action
    # Proceed as if entered manually
else:
    user_input = None

# =========================================================
# HELPERS
# =========================================================
def try_parse_table(text: str):
    """
    Robustly extract and parse JSON table from text.
    Handles:
    - Markdown code blocks (```json ... ```)
    - Plain JSON arrays ([...])
    - Mixed text content
    """
    try:
        # Pattern to find a JSON list: [...]
        # We look for the first '[' and the last ']' to capture the array
        match = re.search(r'\[.*\]', text, re.DOTALL)
        
        extracted_json = text
        if match:
            extracted_json = match.group(0)
        else:
            # Fallback for code blocks if regex failed (e.g. nested brackets issue)
            if "```json" in text:
                extracted_json = text.split("```json")[1].split("```")[0]
            elif "```" in text:
                extracted_json = text.split("```")[1].split("```")[0]

        data = json.loads(extracted_json)
        
        # Ensure it's a list of dicts (table structure)
        if isinstance(data, list) and len(data) > 0 and isinstance(data[0], dict):
            return pd.DataFrame(data)
            
    except Exception:
        # If parsing fails, return None (will be shown as text)
        return None
    return None

def auto_visualize(df):
    """
    Automatically creates a chart if the dataframe is suitable.
    """
    if df.empty:
        return

    # Heuristic: If we have a 'date' column and a numeric column, line chart
    # If we have a 'name'/'product' column and a numeric column, bar chart
    
    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
    date_cols = [c for c in df.columns if 'date' in c.lower()]
    
    if len(numeric_cols) > 0:
        val_col = numeric_cols[0]
        
        # Priority 1: Time Series
        if len(date_cols) > 0:
            date_col = date_cols[0]
            fig = px.line(df, x=date_col, y=val_col, title=f"{val_col} Trend", template="plotly_dark")
            # Custom styling
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            fig.update_traces(line_color="#c084fc", line_width=3)
            st.plotly_chart(fig, use_container_width=True)
            return

        # Priority 2: Categorical Bar
        if len(categorical_cols) > 0:
            cat_col = categorical_cols[0]
            # Limit to top 10 to avoid overcrowding
            if len(df) > 10:
                df = df.head(10)
            fig = px.bar(df, x=cat_col, y=val_col, title=f"{val_col} by {cat_col}", template="plotly_dark", color=val_col)
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)
            return

# =========================================================
# RENDER CHAT HISTORY
# =========================================================
for msg in st.session_state.messages:
    if msg["role"] == "user":
        with st.chat_message("user", avatar="👤"):
            st.markdown(msg["content"])
    else:
        with st.chat_message("assistant", avatar="🤖"):
            content = msg["content"]
            df = try_parse_table(content)
            
            if df is not None:
                st.dataframe(df, use_container_width=True)
                with st.expander("📊 View Chart", expanded=True):
                    auto_visualize(df)
            else:
                st.markdown(content)

# =========================================================
# CHAT INPUT
# =========================================================
# Using a container for sticky effect (optional) or just standard input
placeholder_input = st.chat_input("Ask about sales, customers, products, or orders...")

# Override if quick action was set
if user_input is None:
    user_input = placeholder_input

if user_input:
    user_input = user_input.strip()

    # show user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user", avatar="👤"):
        st.markdown(user_input)

    # get assistant response
    with st.chat_message("assistant", avatar="🤖"):
        # Custom flashy spinner container
        status_placeholder = st.empty()
        with status_placeholder.container():
             with st.spinner("🧠 Agent is thinking..."):
                
                # Prepare context
                history_strings = []
                for m in st.session_state.messages:
                    role_label = "User" if m["role"] == "user" else "Agent"
                    content = m["content"]
                    if len(content) > 500:
                        content = content[:500] + "..."
                    history_strings.append(f"{role_label}: {content}")
                
                history_strings = history_strings[-10:]

                try:
                    # Get last SQL from session
                    last_sql = st.session_state.get("last_sql_query", "")
                    
                    result = agent.invoke({
                        "user_input": user_input,
                        "chat_history": history_strings,
                        "previous_sql": last_sql
                    })
                    
                    if result.get("sql_query"):
                        st.session_state["last_sql_query"] = result["sql_query"]
                    
                except Exception as e:
                    st.error(f"An error occurred: {e}")
                    st.stop()
        
        # Clear spinner
        status_placeholder.empty()

        # Display Result
        answer = result.get("final_answer", "")
        answer = answer.replace("$", "₹")

        df = try_parse_table(answer)

        if df is not None:
            st.dataframe(df, use_container_width=True)
            auto_visualize(df)
        else:
            st.markdown(answer)

    # Store assistant message
    st.session_state.messages.append({"role": "assistant", "content": answer})
    
    # Rerun to clear input if it was a quick action (hacky but works)
    if placeholder_input is None and user_input:
        st.rerun()
