from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional, Any, Tuple
import uvicorn
import logging
import json
import re

# Import the existing agent
from sales_agent import get_langgraph_app

# Setup Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("backend_api")

app = FastAPI(title="Sales Agent API", version="1.0")

# Allow CORS for React Frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Agent
try:
    agent_graph = get_langgraph_app()
    logger.info("Agent Graph initialized successfully.")
except Exception as e:
    logger.critical(f"Failed to load agent: {e}")
    raise e

# Input Models
class ChatRequest(BaseModel):
    message: str
    history: List[str] = [] # Format: "User: ...", "Agent: ..."
    previous_sql: str = ""

# Output Models
class ChatResponse(BaseModel):
    response: str
    sql_query: Optional[str] = None
    data: Optional[List[dict]] = None # Formatted JSON data if available

def extract_json_and_clean_text(text: str) -> Tuple[Optional[List[dict]], str]:
    """
    Extracts JSON list from text and returns both the data and the text WITHOUT the JSON.
    """
    clean_text = text
    data = None
    
    try:
        # Regex to find a JSON list [ ... ]
        # We use matches with reasonable limits to avoid catastrophic backtracking on huge texts, 
        # though standard greedy match with DOTALL is usually fine for this size.
        match = re.search(r'\[.*\]', text, re.DOTALL)
        if match:
            extracted_str = match.group(0)
            try:
                parsed = json.loads(extracted_str)
                if isinstance(parsed, list) and len(parsed) > 0 and isinstance(parsed[0], dict):
                    data = parsed
                    # Remove the JSON string from the original text
                    clean_text = clean_text.replace(extracted_str, "")
            except json.JSONDecodeError:
                pass
    except Exception as e:
        logger.error(f"JSON Extraction Error: {e}")

    # AGGRESSIVE CLEANUP OF MARKDOWN
    # This removes empty ```json blocks or just ``` blocks that might remain
    clean_text = re.sub(r'```json\s*', '', clean_text, flags=re.IGNORECASE)
    clean_text = re.sub(r'```\s*', '', clean_text)
    
    # Remove "INSIGHTS" or specific headers if they appear alone
    clean_text = re.sub(r'INSIGHTS\s*', '', clean_text, flags=re.IGNORECASE)
    
    # Final strip
    clean_text = clean_text.strip()
    
    return data, clean_text

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    logger.info(f"Received message: {request.message}")
    
    try:
        # Invoke Agent
        inputs = {
            "user_input": request.message,
            "chat_history": request.history,
            "previous_sql": request.previous_sql
        }
        
        result = agent_graph.invoke(inputs)
        
        final_answer = result.get("final_answer", "I couldn't generate a response.")
        sql_query = result.get("sql_query")
        
        # Extract data and clean text
        structured_data, clean_response = extract_json_and_clean_text(final_answer)
        
        # If text is empty after cleaning (common if it was ONLY json), add a polite header
        if not clean_response and structured_data:
            clean_response = "The requested data is presented below:"
        
        return ChatResponse(
            response=clean_response,
            sql_query=sql_query,
            data=structured_data
        )

    except Exception as e:
        logger.error(f"Error processing request: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
def health_check():
    return {"status": "ok"}

if __name__ == "__main__":
    uvicorn.run("backend_api:app", host="0.0.0.0", port=8000, reload=True)
