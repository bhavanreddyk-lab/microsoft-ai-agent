from fastapi import FastAPI
from pydantic import BaseModel
from src.agent import ask

app = FastAPI(title="Microsoft AI Agent")

class Query(BaseModel):
    question: str

@app.get("/")
def home():
    return {"status": "AI Agent Running"}

@app.post("/ask")
def ask_agent(query: Query):
    try:
        answer = ask(query.question)
        return {
            "question": query.question,
            "answer": answer
        }
    except Exception as e:
        return {"error": str(e)}