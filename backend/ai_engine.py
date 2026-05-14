import ollama
import google.generativeai as genai

# =========================
# GEMINI SETUP
# =========================
genai.configure(
    api_key="YOUR_GEMINI_KEY"
)

model = genai.GenerativeModel(
    'gemini-2.5-flash'
)

# =========================
# MAIN AI FUNCTION
# =========================
def get_ai_response(message, file_content=""):

    # =========================
    # FILE CONTEXT ADD
    # =========================
    final_prompt = f"""
You are Zenith AI.

The user may upload files.
You CAN access uploaded file contents.

If file content exists:
- analyze it directly
- never say "I cannot access files"
- never refuse
- answer confidently

=========================
USER MESSAGE:
{message}

=========================
UPLOADED FILE CONTENT:
{file_content}
"""

    text = message.lower()

    # =========================
    # GEMINI FACT QUESTIONS
    # =========================
    if any(q in text for q in [
        "who is",
        "history",
        "when",
        "why",
        "explain"
    ]):
        try:
            res = model.generate_content(final_prompt)
            return res.text
        except:
            pass

    # =========================
    # OLLAMA RESPONSE
    # =========================
    response = ollama.chat(
        model="qwen2.5:7b",
        messages=[
            {
                "role": "user",
                "content": final_prompt
            }
        ]
    )

    return response["message"]["content"]