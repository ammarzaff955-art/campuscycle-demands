from pathlib import Path
from campus_analytics import answer_analytics
from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

BASE = Path(__file__).parent
load_dotenv(BASE / ".env")
router = APIRouter()
store = None
dataset = None

def set_dataset(data):
    global dataset
    dataset = data

class Question(BaseModel):
    question: str

def get_store():
    global store
    if store is None:
        files = list((BASE / "docs").glob("*.md"))
        splitter = RecursiveCharacterTextSplitter(chunk_size=600, chunk_overlap=80)
        chunks = splitter.create_documents(
            [f.read_text(encoding="utf-8") for f in files],
            metadatas=[{"source": f.name} for f in files])
        store = FAISS.from_documents(
            chunks, GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001"))
    return store

@router.post("/ask")
def ask(q: Question):
    if dataset is not None:
        result = answer_analytics(q.question, dataset)
        if result is not None:
            return result
    try:
        found = get_store().similarity_search(q.question, k=3)
        context = "\n\n".join(f"[{d.metadata['source']}] {d.page_content}" for d in found)
        prompt = ("Answer only from the context. If it is not enough, say the evidence is "
                  f"insufficient.\n\nContext:\n{context}\n\nQuestion: {q.question}")
        answer = ChatGoogleGenerativeAI(model="gemini-3.1-flash-lite").invoke(prompt)
    except Exception as error:
        print(error)
        raise HTTPException(502, "Assistant is not available. Check the terminal.")
    return {"answer": answer.text,
            "sources": [{"title": d.metadata["source"], "snippet": d.page_content[:200]} for d in found]}