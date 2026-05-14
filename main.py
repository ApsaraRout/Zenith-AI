from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel
from memory import vector_db
import ollama

from google import genai

from PyPDF2 import PdfReader
from docx import Document

import pandas as pd

from gtts import gTTS

import io
import json
import os
import base64

# =========================================================
# GEMINI SETUP
# =========================================================

client = genai.Client(
    api_key="AIzaSyBcym55FF4LubbpOo7qXuhedQYa0_zcEg8"
)

# =========================================================
# FASTAPI
# =========================================================

app = FastAPI()

# =========================================================
# MEMORY
# =========================================================

chat_history = []

file_memory = ""

# =========================================================
# REQUEST MODELS
# =========================================================

class ChatRequest(BaseModel):
    message: str

class SpeakRequest(BaseModel):
    text: str

# =========================================================
# GEMINI FUNCTION
# =========================================================

def ask_gemini(prompt):

    try:

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        return response.text

    except Exception as e:

        return f"Gemini Error: {str(e)}"

# =========================================================
# HOME
# =========================================================

@app.get("/")
def home():

    return {
        "message": "Zenith AI Backend Running 🚀"
    }

# =========================================================
# CHAT API
# =========================================================

@app.post("/chat")
async def chat(request: ChatRequest):

    global file_memory
    global chat_history

    try:

        # =====================================================
        # FILE CONTEXT
        # =====================================================

        if "[User attached file]" in request.message:

            final_message = f"""
User Message:
{request.message}

File Content:
{file_memory[:20000]}
"""

        else:

            # =====================================================
            # VECTOR MEMORY SEARCH
            # =====================================================

            memory = vector_db.similarity_search(
                request.message,
                k=3
            )

            memory_text = ""

            for m in memory:
                memory_text += m.page_content + "\n"

            final_message = f"""
Past Memory:
{memory_text}

Current Message:
{request.message}
"""

        # =====================================================
        # SAVE USER MESSAGE
        # =====================================================

        chat_history.append({
            "role": "user",
            "content": final_message
        })

        # =====================================================
        # LIMIT CHAT MEMORY
        # =====================================================

        if len(chat_history) > 20:
            chat_history = chat_history[-20:]

        # =====================================================
        # DETECT QUERY TYPE
        # =====================================================

        text = request.message.lower()

        CODING_KEYWORDS = [

            "code",
            "python",
            "react",
            "html",
            "css",
            "javascript",
            "bug",
            "error",
            "fix",
            "frontend",
            "backend",
            "api",
            "streamlit",
            "fastapi",
            "sql",
            "database",
            "function",
            "compile",
            "syntax",
            "debug",
            "programming"
        ]

        FACT_KEYWORDS = [

            "who is",
            "what is",
            "when",
            "where is",
            "where",
            "history",
            "president",
            "prime minister",
            "ceo",
            "founder",
            "country",
            "capital",
            "latest",
            "news",
            "current",
            "real",
            "true",
            "explain",
            "tell me about",
            "location",
            "address",
            "map",
            "distance"
        ]

        # =====================================================
        # ROUTING
        # =====================================================

        reply = ""

        # ================= CODING → OLLAMA =================

        if any(word in text for word in CODING_KEYWORDS):

            print("🧠 USING OLLAMA")

            response = ollama.chat(
                model="qwen2.5:7b",
                messages=chat_history
            )

            reply = response["message"]["content"]

        # ================= FACTS → GEMINI =================

        elif (
            "?" in text
            or any(word in text for word in FACT_KEYWORDS)
        ):

            print("✨ USING GEMINI")

            reply = ask_gemini(final_message)

        # ================= NORMAL CHAT → OLLAMA =================

        else:

            print("🧠 NORMAL CHAT USING OLLAMA")

            response = ollama.chat(
                model="qwen2.5:7b",
                messages=chat_history
            )

            reply = response["message"]["content"]

        # =====================================================
        # SAVE AI RESPONSE
        # =====================================================

        chat_history.append({
            "role": "assistant",
            "content": reply
        })

        # =====================================================
        # SAVE TO VECTOR DB
        # =====================================================

        vector_db.add_texts([
            f"User: {request.message}",
            f"Assistant: {reply}"
        ])


        # =====================================================
        # RETURN RESPONSE
        # =====================================================

        return {
            "reply": reply
        }

    except Exception as e:

        return {
            "reply": f"Backend Error: {str(e)}"
        }

@app.post("/upload")
async def upload(file: UploadFile = File(...)):

    global file_memory

    text = ""

    try:

        # =====================================================
        # PDF
        # =====================================================

        if file.filename.endswith(".pdf"):

            pdf_bytes = await file.read()

            pdf_reader = PdfReader(
                io.BytesIO(pdf_bytes)
            )

            for page in pdf_reader.pages:

                t = page.extract_text()

                if t:
                    text += t + "\n"

        # =====================================================
        # DOCX
        # =====================================================

        elif file.filename.endswith(".docx"):

            doc_bytes = await file.read()

            doc = Document(
                io.BytesIO(doc_bytes)
            )

            for para in doc.paragraphs:

                text += para.text + "\n"

        # =====================================================
        # CSV
        # =====================================================

        elif file.filename.endswith(".csv"):

            csv_bytes = await file.read()

            df = pd.read_csv(
                io.BytesIO(csv_bytes)
            )

            text = df.to_string()

        # =====================================================
        # XLSX
        # =====================================================

        elif file.filename.endswith(".xlsx"):

            excel_bytes = await file.read()

            df = pd.read_excel(
                io.BytesIO(excel_bytes)
            )

            text = df.to_string()

        # =====================================================
        # JSON
        # =====================================================

        elif file.filename.endswith(".json"):

            json_bytes = await file.read()

            data = json.loads(
                json_bytes.decode(
                    "utf-8",
                    errors="ignore"
                )
            )

            text = json.dumps(
                data,
                indent=2
            )

        # =====================================================
        # TXT / CODE
        # =====================================================

        else:

            file_bytes = await file.read()

            text = file_bytes.decode(
                "utf-8",
                errors="ignore"
            )

        # =====================================================
        # SAVE FILE MEMORY
        # =====================================================

        file_memory = text[:100000]

        print("\n========== FILE RECEIVED ==========")
        print(file.filename)
        print(file_memory[:1000])

        return {
            "status": "success",
            "chars": len(file_memory)
        }

    except Exception as e:

        return {
            "error": str(e)
        }

# =========================================================
# CLEAR FILE MEMORY
# =========================================================

@app.post("/clear_file")
async def clear_file():

    global file_memory

    file_memory = ""

    return {
        "status": "file cleared"
    }

# =========================================================
# CLEAR CHAT MEMORY
# =========================================================

@app.post("/clear_memory")
async def clear_memory():

    global chat_history

    chat_history = []

    return {
        "status": "memory cleared"
    }

# =========================================================
# SPEAK API
# =========================================================

@app.post("/speak")
async def speak(request: SpeakRequest):

    try:

        os.makedirs(
            "temp",
            exist_ok=True
        )

        text = request.text[:2500]

        tts = gTTS(
            text=text,
            lang="en",
            tld="co.in",
            slow=False
        )

        audio_path = "temp/response.mp3"

        tts.save(audio_path)

        with open(audio_path, "rb") as f:

            audio_bytes = f.read()

        audio_base64 = base64.b64encode(
            audio_bytes
        ).decode()

        return {
            "audio": audio_base64
        }

    except Exception as e:

        return {
            "error": str(e)
        }