import os
import sqlite3
from dotenv import load_dotenv

from langchain.tools import tool
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from qdrant_client import QdrantClient
from pydantic import BaseModel

from langgraph.prebuilt import create_react_agent

load_dotenv()

print("⏳ Loading tools and models...")

# ─────────────────────────────
# EMBEDDINGS + VECTOR DB
# ─────────────────────────────
embeddings_model = HuggingFaceEmbeddings(
    model_name="all-MiniLM-L6-v2"
)

qdrant_client = QdrantClient(url="http://localhost:6333")

# ─────────────────────────────
# TOOL 1: SQL
# ─────────────────────────────
@tool
def execute_sql(query: str) -> str:
    """Run SQL on revenue table only"""

    print(f"\n🔍 Running SQL: {query}")

    try:
        if " OR " in query.upper():
            return "ERROR: OR not allowed. Split queries."

        conn = sqlite3.connect("database/financial_data.db")
        cursor = conn.cursor()
        cursor.execute(query)
        results = cursor.fetchall()
        conn.close()

        return str(results) if results else "No results found."

    except Exception as e:
        return f"SQL Error: {e}"

# ─────────────────────────────
# TOOL 2: VECTOR SEARCH
# ─────────────────────────────
class VectorInput(BaseModel):
    question: str


@tool("search_vector_db", args_schema=VectorInput)
def search_vector_db(question: str) -> str:
    """Search Microsoft reports"""

    print(f"\n🔍 Searching PDFs for: {question}")

    vector = embeddings_model.embed_query(question)

    results = qdrant_client.search(
        collection_name="reports",
        query_vector=vector,
        limit=3
    )

    if not results:
        return "No relevant info found."

    return "\n\n---\n\n".join(
        f"[{r.payload.get('company_name','MS')} {r.payload.get('document_year','')}]"
        f"\n{r.payload.get('text','')}"
        for r in results
    )

# ─────────────────────────────
# LLM
# ─────────────────────────────
print("⏳ Connecting to Groq...")

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY")
)

# ─────────────────────────────
# PROMPT
# ─────────────────────────────
system_prompt = """
You are a Microsoft financial analyst.

Use only these tools:
- execute_sql → revenue data
- search_vector_db → reports

Rules:
- No OR in SQL
- One tool per question
- Do not invent tables
"""

# ─────────────────────────────
# AGENT (FIXED)
# ─────────────────────────────
agent = create_react_agent(
    model=llm,
    tools=[execute_sql, search_vector_db],
    prompt=system_prompt
)

print("✅ Agent ready!")

# ─────────────────────────────
# ASK FUNCTION
# ─────────────────────────────
def ask(question: str):
    print("\n" + "=" * 50)
    print(f"🤖 Question: {question}")
    print("=" * 50)

    result = agent.invoke({"messages": [("user", question)]})
    return result["messages"][-1].content


# ─────────────────────────────
# TEST
# ─────────────────────────────
if __name__ == "__main__":
    print(ask("What was Microsoft revenue in 2023?"))