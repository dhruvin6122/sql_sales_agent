# Nexora Sales AI

![Nexora Sales AI Banner](https://img.shields.io/badge/Nexora-Sales%20AI-indigo?style=for-the-badge)

**Nexora Sales AI** is a cutting-edge, autonomous sales analytics agent designed to interact with your business data using natural language. Built with a "Glass Prism" aesthetic, it combines a sleek, modern React frontend with a powerful Agentic Python backend.

Created by **Dhruvin Patel**, AI Engineer.

---

## 🚀 Features

-   **Natural Language Querying**: Ask questions like "What were the total sales yesterday?" or "Show me top 5 products".
-   **Autonomous SQL Generation**: The agent (powered by LangGraph & Ollama/Qwen) internally reasons, verifies, and executes SQL queries against your SQLite database.
-   **Strict Formal Tone**: Delivers professional, business-grade responses without conversational fluff.
-   **Hallucination Prevention**: Includes robust validation steps to ensure data accuracy and handles empty states gracefully.
-   **Glass Prism UI**: A premium, dark-mode styling with glassmorphism effects, radial gradients, and fluid animations.
-   **Structured Data Visualization**: Automatically renders SQL results into clean, responsive tables.

---

## 🛠 Tech Stack

### Frontend
-   **React** (Vite)
-   **Tailwind CSS** (Styling)
-   **Framer Motion** (Animations)
-   **Lucide React** (Icons)
-   **Axios** (API Communication)

### Backend
-   **FastAPI** (API Server)
-   **LangChain / LangGraph** (Agentic Workflow)
-   **Ollama** (LLM Provider - running `qwen3-coder:480b-cloud`)
-   **SQLite** (Database)

---

## 📦 Installation & Setup

### Prerequisites
-   Node.js & npm
-   Python 3.10+
-   Ollama (installed and running with the required model)

### 1. Backend Setup

```bash
# Navigate to the root directory
# Install Python dependencies (ensure you have virtualenv active)
pip install fastapi uvicorn langchain langchain-community langchain-ollama langgraph

# Start the Backend Server
python backend_api.py
```
*The server will start at `http://localhost:8000`.*

### 2. Frontend Setup

```bash
# Navigate to the client directory
cd client

# Install dependencies
npm install

# Start the Development Server
npm run dev
```
*The app will run at `http://localhost:5173`.*

---

## 🧠 Architecture

**Nexora** follows a strict **ReAct (Reason → Act → Observe)** pattern:
1.  **Reasoning Node**: The agent analyzes the user request and schema to propose a SQL query.
2.  **Validation Node**: The SQL is checked for safety (no `DROP`/`DELETE`) and validity.
3.  **Execution Node**: Safe queries are executed against `sales.db`. Single-value tuple results (e.g., `[(106,)]`) are automatically cleaned.
4.  **Formatting Node**: The raw data is transformed into a strictly formal business response or a JSON structure for table rendering.

---

## 🎨 UI Theme: "Glass Prism"

The interface is designed with a "Glass Prism" philosophy:
-   **Deep Space Background**: `slate-900` to `indigo-950` gradients.
-   **Glass Cards**: Translucent elements with `backdrop-blur-md` and subtle white borders.
-   **Input**: A matte, distraction-free glass input bar that stays grounded at the bottom.
-   **Typography**: Using 'Outfit' font for a modern, clean look.

---

## 📄 License

This project is open-source and available under the [MIT License](LICENSE).

---

*Built with ❤️ by Dhruvin Patel.*
