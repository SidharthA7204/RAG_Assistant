# ==============================
# Fix Python path for utils import
# ==============================
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# ==============================
# Imports
# ==============================
import time
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from google import genai

from utils.retriever import retrieve_top_chunks

# Optional: OpenAI (use when LLM_PROVIDER=openai for free-tier alternative)
try:
    from openai import OpenAI as OpenAIClient
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False
    OpenAIClient = None


# ==============================
# Load Environment Variables
# ==============================
load_dotenv()

# Demo mode: skip real API calls (for testing/submission when quota is exceeded)
DEMO_MODE = os.getenv("DEMO_MODE", "").lower() in ("1", "true", "yes")

# LLM provider: "openai" or "gemini" (allowed by assessment: OpenAI / Gemini / Claude / Mistral)
LLM_PROVIDER = (os.getenv("LLM_PROVIDER") or "gemini").strip().lower()
if LLM_PROVIDER not in ("openai", "gemini"):
    LLM_PROVIDER = "gemini"

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not DEMO_MODE:
    if LLM_PROVIDER == "openai":
        if not OPENAI_API_KEY:
            raise ValueError("❌ OPENAI_API_KEY not found in .env (set LLM_PROVIDER=openai to use OpenAI)")
        if not HAS_OPENAI:
            raise ValueError("❌ Install OpenAI: pip install openai")
        client = OpenAIClient(api_key=OPENAI_API_KEY)
        gemini_client = None
    else:
        if not GEMINI_API_KEY:
            raise ValueError("❌ GEMINI_API_KEY not found in .env")
        client = None
        gemini_client = genai.Client(api_key=GEMINI_API_KEY)
else:
    client = None
    gemini_client = None


# ==============================
# FastAPI App
# ==============================
app = FastAPI(title="Production RAG Assistant")

# CORS so frontend on Vite (localhost:5173) can call backend
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==============================
# Request Schema
# ==============================
class ChatRequest(BaseModel):
    sessionId: str
    message: str


# ==============================
# Prompt Builder
# ==============================
def build_prompt(context_chunks, question):

    context = "\n\n".join(
        [chunk["text"] for chunk in context_chunks]
    )

    prompt = f"""
You are a professional company support assistant.

RULES:
- Answer ONLY using provided context.
- Do NOT guess.
- If information is missing say:
"I don't have enough information from the knowledge base."

CONTEXT:
{context}

USER QUESTION:
{question}

ANSWER:
"""

    return prompt


# ==============================
# Health Check Route
# ==============================
@app.get("/")
def home():
    status = "✅ RAG Assistant Running"
    if DEMO_MODE:
        status += " (DEMO MODE — mock replies, no LLM API)"
    else:
        status += f" (LLM: {LLM_PROVIDER})"
    return {"status": status}


# ==============================
# Chat Endpoint
# ==============================
@app.post("/api/chat")
async def chat(request: ChatRequest):

    try:
        user_message = request.message.strip()

        if not user_message:
            raise HTTPException(
                status_code=400,
                detail="Message cannot be empty"
            )

        # ✅ STEP 1 — Retrieve relevant chunks
        retrieved_chunks = retrieve_top_chunks(user_message)

        if len(retrieved_chunks) == 0:
            return {
                "reply": "I don't have enough information from the knowledge base.",
                "retrievedChunks": 0
            }

        # ✅ STEP 2 — Build prompt
        prompt = build_prompt(
            retrieved_chunks,
            user_message
        )

        # ✅ DEMO MODE — return mock reply (no Gemini call, for testing/submission)
        if DEMO_MODE:
            mock_reply = (
                "Based on the knowledge base: "
                + (retrieved_chunks[0]["text"][:400].strip() + "..." if len(retrieved_chunks[0]["text"]) > 400 else retrieved_chunks[0]["text"].strip())
            )
            return {
                "reply": mock_reply,
                "retrievedChunks": len(retrieved_chunks)
            }

        # ✅ STEP 3 — LLM Generation (OpenAI or Gemini) with retry on rate limit
        max_retries = 2
        last_error = None
        for attempt in range(max_retries + 1):
            try:
                if LLM_PROVIDER == "openai":
                    response = client.chat.completions.create(
                        model="gpt-3.5-turbo",
                        messages=[{"role": "user", "content": prompt}],
                    )
                    reply_text = response.choices[0].message.content
                else:
                    response = gemini_client.models.generate_content(
                        model="gemini-2.0-flash",
                        contents=prompt,
                    )
                    reply_text = response.text
                return {
                    "reply": reply_text,
                    "retrievedChunks": len(retrieved_chunks),
                }
            except Exception as e:
                last_error = e
                err_str = str(e).upper()
                is_rate_limit = (
                    "429" in err_str
                    or "RESOURCE_EXHAUSTED" in err_str
                    or "rate_limit" in err_str
                )
                if is_rate_limit and attempt < max_retries:
                    time.sleep(15)
                    continue
                raise

        if last_error:
            raise last_error

    except HTTPException:
        raise
    except Exception as e:
        err_str = str(e).upper()
        # Return 503 with a clear message when Gemini quota is exceeded
        if "429" in err_str or "RESOURCE_EXHAUSTED" in err_str or "QUOTA" in err_str or "RATE_LIMIT" in err_str:
            raise HTTPException(
                status_code=503,
                detail=(
                    "AI service is temporarily over quota. "
                    "Try again in a minute, or switch LLM (e.g. set LLM_PROVIDER=openai and OPENAI_API_KEY in .env)."
                )
            )
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )