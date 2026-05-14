from PyPDF2 import PdfReader
from docx import Document
import pandas as pd
import json
import io
import zipfile

# =========================
# PROCESS FILE
# =========================
async def process_file(file):

    text = ""

    try:

        # ================= PDF =================
        if file.filename.endswith(".pdf"):

            pdf_bytes = await file.read()

            pdf_reader = PdfReader(io.BytesIO(pdf_bytes))

            for page in pdf_reader.pages:

                t = page.extract_text()

                if t:
                    text += t + "\n"

        # ================= DOCX =================
        elif file.filename.endswith(".docx"):

            doc_bytes = await file.read()

            doc = Document(io.BytesIO(doc_bytes))

            for para in doc.paragraphs:
                text += para.text + "\n"

        # ================= CSV =================
        elif file.filename.endswith(".csv"):

            csv_bytes = await file.read()

            df = pd.read_csv(io.BytesIO(csv_bytes))

            text = df.to_string()

        # ================= XLSX =================
        elif file.filename.endswith(".xlsx"):

            excel_bytes = await file.read()

            df = pd.read_excel(io.BytesIO(excel_bytes))

            text = df.to_string()

        # ================= JSON =================
        elif file.filename.endswith(".json"):

            json_bytes = await file.read()

            data = json.loads(json_bytes.decode())

            text = json.dumps(data, indent=2)

        # ================= TXT / CODE =================
        elif file.filename.endswith((
            ".txt",
            ".py",
            ".js",
            ".html",
            ".css",
            ".cpp",
            ".java"
        )):

            file_bytes = await file.read()

            text = file_bytes.decode("utf-8", errors="ignore")

        # ================= ZIP =================
        elif file.filename.endswith(".zip"):

            zip_bytes = await file.read()

            z = zipfile.ZipFile(io.BytesIO(zip_bytes))

            for name in z.namelist():

                try:
                    with z.open(name) as f:
                        content = f.read().decode(
                            "utf-8",
                            errors="ignore"
                        )

                        text += f"\nFILE: {name}\n{content[:3000]}"

                except:
                    pass

        # ================= OTHER =================
        else:

            text = f"Uploaded file: {file.filename}"

    except Exception as e:

        text = f"Error reading file: {e}"

    return text