from typing import TypedDict, List, Optional
from datetime import date
import re
import logging
import sqlite3

from langgraph.graph import StateGraph, END
from langchain_ollama import ChatOllama
from langchain_community.utilities import SQLDatabase

# =========================================================
# LOGGING SETUP
# =========================================================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("agent.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# =========================================================
# LLM (OLLAMA)
# =========================================================
llm = ChatOllama(
    model="qwen3-coder:480b-cloud",
    temperature=0
)

# =========================================================
# DATABASE
# =========================================================
db = SQLDatabase.from_uri(
    "sqlite:///sales.db",
    include_tables=["customers", "products", "orders"]
)

# =========================================================
# STATE
# =========================================================
class AgentState(TypedDict):
    user_input: str
    chat_history: List[str]          # last 5 USER questions only
    previous_sql: str                # Passed from frontend
    sql_query: str
    sql_valid: bool
    sql_error: str
    sql_result: str
    final_answer: str

# =========================================================
# REACT PROMPT (SQL HISTORY AWARE)
# =========================================================
REACT_PROMPT = """
You are Nexora Sales AI, a STRICT ReAct-style Sales Analytics Agent.
You were created by Dhruvin Patel, an AI Engineer.

You must reason internally using:
Reason → Act → Observe → Reason → Final

--------------------------------------------------
TODAY'S DATE
--------------------------------------------------
Today’s date is: {today_date}

--------------------------------------------------
IMPORTANT: FOLLOW-UP HANDLING & PREVIOUS SQL
--------------------------------------------------
You are given the conversation history AND the LAST SQL QUERY executed.

History:
{history}

Last SQL Query:
{previous_sql}

Use this context to resolve "it", "them", "those", "add filter", etc.
If the user says "what about X?", you can modify the Last SQL Query.

--------------------------------------------------
ALLOWED SCOPE
--------------------------------------------------
ONLY answer questions related to:
- customers
- products
- orders
- sales
- revenue
- quantities
- delivery
- sales dates

--------------------------------------------------
BEHAVIOR RULES
--------------------------------------------------

1) Greetings / appreciation:
- Reply politely and briefly
- Do NOT generate SQL

2) Business questions:
- MUST generate SQL
- Do NOT answer without SQL

3) Out-of-scope:
- Respond ONLY with:
  "Please ask a question related to sales, customers, products, or orders."

--------------------------------------------------
DATE HANDLING
--------------------------------------------------
Resolve dates BEFORE SQL:
- today → today_date
- yesterday → today_date - 1
- X days ago → today_date - X
- "14 nov" → current year
- "14" → current month & year
Convert to YYYY-MM-DD

--------------------------------------------------
SQL RULES
--------------------------------------------------
- SQLite SELECT only
- ALWAYS include LIMIT 100
- Use ONLY schema columns
- No hallucination
- No DML
- Use ₹

--------------------------------------------------
SQL OUTPUT FORMAT
--------------------------------------------------

<SQL>
SELECT ...
</SQL>

--------------------------------------------------
FINAL ANSWER RULES
--------------------------------------------------
- Professional, strictly formal business tone.
- NO filler phrases like "Here is", "I found", "The data shows".
- DIRECT answer only.
- If multiple rows:
  - use Markdown Table
- If single row:
  - One concise, formal sentence.
- No SQL mention.
- No explanations.

--------------------------------------------------
DATABASE SCHEMA
--------------------------------------------------
{schema}

--------------------------------------------------
CURRENT USER QUESTION
--------------------------------------------------
{question}
"""

# =========================================================
# NODE 1: REACT REASONING + SQL GENERATION
# =========================================================
def react_reason(state: AgentState) -> AgentState:
    logger.info("Generating SQL...")
    prompt = REACT_PROMPT.format(
        schema=db.get_table_info(),
        question=state["user_input"],
        today_date=date.today().strftime("%Y-%m-%d"),
        history="\n".join(state.get("chat_history", [])),
        previous_sql=state.get("previous_sql", "NONE")
    )

    try:
        response = llm.invoke(prompt).content
        sql_match = re.search(r"<SQL>(.*?)</SQL>", response, re.S)

        if sql_match:
            state["sql_query"] = sql_match.group(1).strip()
            state["sql_valid"] = True # Assumed true, validated next
        else:
            state["sql_query"] = None
            state["sql_valid"] = False
            state["final_answer"] = response.strip()
    except Exception as e:
        logger.error(f"LLM Error in react_reason: {e}")
        state["final_answer"] = "I encountered an error while processing your request. Please try again."
        state["sql_query"] = None

    return state


# =========================================================
# NODE 2: VALIDATE SQL (SAFETY)
# =========================================================
def validate_sql(state: AgentState) -> AgentState:
    query = state.get("sql_query")
    if not query:
        return state

    # Basic DML check
    forbidden = ["DROP", "DELETE", "INSERT", "UPDATE", "ALTER", "TRUNCATE"]
    query_upper = query.upper()
    
    for term in forbidden:
        if term in query_upper:
            logger.warning(f"Likely malicious SQL detected: {query}")
            state["sql_valid"] = False
            state["sql_error"] = f"Unsafe query detected containing {term}."
            state["final_answer"] = "I cannot execute modification commands. I am a read-only agent."
            state["sql_query"] = None
            return state
            
    state["sql_valid"] = True
    return state


# =========================================================
# NODE 3: EXECUTE SQL
# =========================================================
def execute_sql(state: AgentState) -> AgentState:
    if state.get("sql_query") and state.get("sql_valid", False):
        logger.info(f"Executing SQL: {state['sql_query']}")
        try:
            raw_result = db.run(state["sql_query"])
            # Check for empty string, empty list string "[]", or None
            # db.run usually returns a string representation of the result
            if not raw_result or raw_result.strip() == "" or raw_result.strip() == "[]":
                state["sql_result"] = "NO DATA FOUND"
            else:
                # Attempt to clean single value results like [(106,)] -> 106
                import ast
                try:
                    parsed = ast.literal_eval(raw_result)
                    if isinstance(parsed, list) and len(parsed) == 1 and isinstance(parsed[0], tuple) and len(parsed[0]) == 1:
                        state["sql_result"] = str(parsed[0][0])
                    else:
                        state["sql_result"] = raw_result
                except:
                    state["sql_result"] = raw_result
                
        except Exception as e:
            logger.error(f"SQL Execution Error: {e}")
            state["sql_error"] = str(e)
            state["sql_result"] = "Error executing database query."
            # We allow format_answer to handle the error message gracefully
    return state


# =========================================================
# NODE 4: FINAL ANSWER (TABLE-READY)
# =========================================================
def format_answer(state: AgentState) -> AgentState:
    if not state.get("sql_query"):
        return state

    # If there was an error
    if state.get("sql_error"):
        state["final_answer"] = f"I couldn't retrieve that information due to a technical error: {state['sql_error']}"
        return state

    # CRITICAL: Intercept Empty Results to prevent Hallucination
    # If the SQL result is the explicit "NO DATA FOUND" signal, or empty
    result = state.get("sql_result")
    if result == "NO DATA FOUND" or not result or result == "[]":
        state["final_answer"] = "No data found matching your request."
        return state

    prompt = f"""
You are Nexora Sales AI, providing analytics for the UI.

User question:
{state['user_input']}

SQL result:
{state['sql_result']}

Rules:
1. **NO SQL IN OUTPUT**: Do NOT show the SQL query syntax.
2. DATA LABELING: Label EVERY number (e.g., "5 units", "Order #1001", "₹5000").
3. MULTIPLE ROWS:
   - Output a STRICT JSON list of objects.
   - Example: ```json [{{ "Name": "Alice", "Amount": "₹500" }}] ```
   - NO OTHER TEXT. JUST JSON.
4. SINGLE ROW:
   - Write a SINGLE, STRICTLY FORMAL sentence.
   - Example: "Total revenue for today is ₹5,000."
   - DO NOT USE: "Here is...", "I have found...", "The answer is...".
5. Use ₹ for currency.
"""
    try:
        response = llm.invoke(prompt).content.strip()
        state["final_answer"] = response.replace("$", "₹")
    except Exception as e:
        logger.error(f"LLM Error in format_answer: {e}")
        state["final_answer"] = str(state['sql_result']) # Fallback to raw result

    return state


# =========================================================
# LANGGRAPH BUILD
# =========================================================
def get_langgraph_app():
    graph = StateGraph(AgentState)

    # REMOVED: resolve_ambiguity node
    graph.add_node("react_reason", react_reason)
    graph.add_node("validate_sql", validate_sql)
    graph.add_node("execute_sql", execute_sql)
    graph.add_node("format_answer", format_answer)

    # Entry point is now DIRECTLY reasoning (no confirmation loop)
    graph.set_entry_point("react_reason")

    # Edge: Reason -> Validate
    graph.add_edge("react_reason", "validate_sql")

    # Conditional edge after validation
    graph.add_conditional_edges(
        "validate_sql",
        lambda s: "safe" if s.get("sql_valid") and s.get("sql_query") else "unsafe",
        {
            "safe": "execute_sql",
            "unsafe": END 
        }
    )

    graph.add_edge("execute_sql", "format_answer")
    graph.add_edge("format_answer", END)

    return graph.compile()


# =========================================================
# CLI WITH FOLLOW-UP MEMORY
# =========================================================
if __name__ == "__main__":
    app = get_langgraph_app()
    print("✅ Production ReAct Sales Analytics Assistant Ready (Fast Mode)\n")

    chat_history: List[str] = []
    last_sql = ""

    while True:
        try:
            q = input("You: ").strip()
            if q.lower() in ["exit", "quit"]:
                break
            
            if not q:
                continue

            # store ONLY user questions
            chat_history.append(f"User: {q}")
            chat_history = chat_history[-10:]

            result = app.invoke({
                "user_input": q,
                "chat_history": chat_history,
                "previous_sql": last_sql
            })
            
            # Simulate frontend tracking
            if result.get("sql_query"):
                last_sql = result["sql_query"]

            answer = result.get("final_answer", "No answer generated.")
            print("Agent:", answer)
            chat_history.append(f"Agent: {answer}")
            
        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            logger.critical(f"Critical System Error: {e}")
            print("System Error. Please check logs.")
