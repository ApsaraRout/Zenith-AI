from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel
from memory import vector_db
import ollama

from fastapi.middleware.cors import CORSMiddleware

from PyPDF2 import PdfReader
from docx import Document

import pandas as pd

from gtts import gTTS

import io
import json
import os
import base64


# =========================================================
# FASTAPI
# =========================================================

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================================================
# MEMORY
# =========================================================

chat_history = []

file_memory = ""

# =========================================================
# SYSTEM PROMPT
# =========================================================

SYSTEM_PROMPT = """
You are Zenith AI.

Rules:
- Always reply in English or Hinglish only.
- Never reply in Chinese, Japanese, or Korean.
- If uploaded data is unclear or unreadable,
  say:
  "I could not properly understand the uploaded file."
- Do not invent fake meanings from Excel sheets.
- Keep answers clean, short, and useful.
- If user asks from uploaded file, answer only from file.
"""

# =========================================================
# LANGUAGE DETECTION
# =========================================================

def contains_cjk(text):

    for char in text:

        if (
            '\u4e00' <= char <= '\u9fff' or
            '\u3040' <= char <= '\u30ff' or
            '\uac00' <= char <= '\ud7af'
        ):
            return True

    return False

# =========================================================
# REQUEST MODELS
# =========================================================

class ChatRequest(BaseModel):
    message: str


class SpeakRequest(BaseModel):
    text: str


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
You must answer ONLY from the uploaded file.

User Message:
{request.message}

Uploaded File Content:
{file_memory[:50000]}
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
        # LIMIT CHAT HISTORY
        # =====================================================

        if len(chat_history) > 20:
            chat_history = chat_history[-20:]

        # =====================================================
        # OLLAMA RESPONSE
        # =====================================================

        print("🧠 USING OLLAMA")

        response = ollama.chat(
            model="qwen2.5:7b",
            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                }
            ] + chat_history
        )

        reply = response["message"]["content"]

        # =====================================================
        # REMOVE CHINESE RESPONSES
        # =====================================================

        if contains_cjk(reply):

            print("⚠️ Chinese/Japanese/Korean detected.")

            reply = (
                "Sorry, I could not properly understand "
                "the uploaded file data. "
                "Please upload a cleaner file or ask clearly."
            )

        # =====================================================
        # AUTO CLEAR FILE MEMORY
        # =====================================================

        if "[User attached file]" in request.message:
            file_memory = ""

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

        if not contains_cjk(reply):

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


# =========================================================
# FILE UPLOAD API
# =========================================================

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
        # TXT / CODE FILES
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

        file_memory = text[:50000]

        print("\n========== FILE RECEIVED ==========")
        print(file.filename)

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