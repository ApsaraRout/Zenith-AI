from fastapi import APIRouter
from pydantic import BaseModel
import ollama
from fastapi import UploadFile, File
from services.rag import ingest_file
from services.rag import retrieve_context

router = APIRouter()


class ChatRequest(BaseModel):
    message: str


@router.post("/chat")

def chat(request: ChatRequest):

    # GET RELEVANT CONTEXT
    context = retrieve_context(request.message)

    # SYSTEM PROMPT
    system_prompt = f"""

You are Zenith AI.

Behave like ChatGPT and Grok.

You are:
- smart
- professional
- coding assistant
- research assistant
- document analyzer

Use uploaded file knowledge while answering.

DOCUMENT CONTEXT:
{context}

"""

    # AI RESPONSE
    response = ollama.chat(
        model="llama3",
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": request.message
            }
        ]
    )

    return {
        "response": response["message"]["content"]
    }
@router.post("/upload")

async def upload_file(file: UploadFile = File(...)):

    try:

        content = await file.read()

        # TRY UTF-8
        try:
            text = content.decode("utf-8")
        except:
            text = str(content)

        # INGEST INTO VECTOR DB
        ingest_file(text)

        return {
            "status": "success",
            "filename": file.filename,
            "message": "File uploaded successfully"
        }

    except Exception as e:

        return {
            "status": "error",
            "message": str(e)
        }