from PyPDF2 import PdfReader
from docx import Document
import pandas as pd
import json


def extract_text(uploaded_file):

    text = ""

    try:

        # PDF
        if uploaded_file.type == "application/pdf":

            pdf_reader = PdfReader(uploaded_file)

            for page in pdf_reader.pages:

                extracted = page.extract_text()

                if extracted:
                    text += extracted + "\n"

        # DOCX
        elif uploaded_file.name.endswith(".docx"):

            doc = Document(uploaded_file)

            for para in doc.paragraphs:
                text += para.text + "\n"

        # CSV
        elif uploaded_file.name.endswith(".csv"):

            df = pd.read_csv(uploaded_file)

            text = df.to_string()

        # XLSX
        elif uploaded_file.name.endswith(".xlsx"):

            df = pd.read_excel(uploaded_file)

            text = df.to_string()

        # JSON
        elif uploaded_file.name.endswith(".json"):

            data = json.load(uploaded_file)

            text = json.dumps(data, indent=2)

        # TXT / CODE FILES
        elif (
            uploaded_file.type.startswith("text")
            or uploaded_file.name.endswith(".py")
            or uploaded_file.name.endswith(".js")
            or uploaded_file.name.endswith(".html")
            or uploaded_file.name.endswith(".css")
            or uploaded_file.name.endswith(".java")
            or uploaded_file.name.endswith(".cpp")
        ):

            text = uploaded_file.read().decode(
                "utf-8",
                errors="ignore"
            )

        # OTHER FILES
        else:

            raw = uploaded_file.read()

            text = str(raw[:100000])

    except Exception as e:

        text = f"Could not read file: {e}"

    return text