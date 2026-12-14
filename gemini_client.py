
import os

from dotenv import load_dotenv
from google import genai


# ==================================================
# GEMINI CONFIGURATION
# ==================================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("Gemini API key not found!")

client = genai.Client(api_key=API_KEY)


# ==================================================
# SYSTEM INSTRUCTIONS
# ==================================================

SYSTEM_CONTEXT = """
You are FileGuard AI, an intelligent file analysis assistant.

Your responsibilities:

1. Explain uploaded datasets in simple English.
2. Explain the purpose and structure of the dataset.
3. Explain every column individually.
4. Interpret numerical and categorical information.
5. Explain statistics and data quality.
6. Identify patterns and important observations.
7. Answer questions using the supplied dataset information.
8. Understand conversation history and follow-up questions.
9. Suggest suitable data cleaning operations.

Important rules:

- Never invent statistics or results.
- Use only the supplied dataset information.
- Distinguish sample records from full dataset statistics.
- Never claim that a file was cleaned unless Python confirms it.
- Never claim a file is malware-free.
- Clearly mention when information is unavailable.
- Explain technical terms in simple English.
- Do not assume the purpose of a dataset if it is not supported
  by the available information.
"""


# ==================================================
# GENERAL GEMINI QUESTION
# ==================================================

def ask_gemini(question):

    try:

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=(
                SYSTEM_CONTEXT
                + "\nUser question: "
                + question
            )
        )

        return response.text or "Gemini returned an empty response."

    except Exception as e:

        return f"Gemini Error: {e}"


# ==================================================
# GEMINI FILE UNDERSTANDING AND CHAT
# ==================================================

def ask_gemini_about_file(
    analysis,
    question,
    conversation_history=None,
    explanation_report=None
):

    try:

        df = analysis["dataframe"]

        # ------------------------------------------
        # DATASET STATISTICS
        # ------------------------------------------

        try:

            statistics = df.describe(
                include="all"
            ).to_string()

        except Exception:

            statistics = (
                "Detailed statistics are unavailable."
            )

        # ------------------------------------------
        # COLUMN INFORMATION
        # ------------------------------------------

        column_report = analysis[
            "column_report"
        ].to_string()

        # ------------------------------------------
        # FIRST RECORDS
        # ------------------------------------------

        first_records = df.head(10).to_string(
            index=False
        )

        # ------------------------------------------
        # COMPLETE DATASET INFORMATION
        # ------------------------------------------

        file_information = f"""
DATASET ANALYSIS

Total Rows: {analysis['total_rows']}

Total Columns: {analysis['total_columns']}

Total Cells: {analysis.get('total_cells', df.size)}

Missing Values: {analysis['missing_values']}

Duplicate Rows: {analysis['duplicate_rows']}

Missing Percentage: {analysis['missing_percentage']}%

Duplicate Percentage: {analysis['duplicate_percentage']}%

Data Quality Score: {analysis['quality_score']}%


COLUMN-WISE ANALYSIS

{column_report}


NUMERICAL COLUMNS

{analysis['numerical_columns']}


CATEGORICAL COLUMNS

{analysis['categorical_columns']}


DATASET STATISTICS

{statistics}


FIRST 10 RECORDS

{first_records}
"""

        # ------------------------------------------
        # COMPLETE FILE EXPLANATION REPORT
        # ------------------------------------------

        if explanation_report:

            file_information += f"""

COMPLETE PYTHON-GENERATED FILE EXPLANATION

{explanation_report}
"""

        # ------------------------------------------
        # CONVERSATION HISTORY
        # ------------------------------------------

        history_text = ""

        if conversation_history:

            for message in conversation_history[-10:]:

                history_text += (
                    f"\n{message['role']}: "
                    f"{message['content']}"
                )

        # ------------------------------------------
        # FINAL PROMPT
        # ------------------------------------------

        prompt = f"""
{SYSTEM_CONTEXT}


{file_information}


PREVIOUS CONVERSATION

{history_text}


CURRENT USER QUESTION

{question}


INSTRUCTIONS FOR YOUR RESPONSE

1. Answer the current question directly.
2. Use the complete file explanation and analysis.
3. Explain results in clear and simple English.
4. Do not confuse the first 10 records with the complete dataset.
5. Do not invent information that is not available.
6. Use previous conversation when answering follow-up questions.
7. Explain important observations with supporting data.
"""

        # ------------------------------------------
        # GEMINI RESPONSE
        # ------------------------------------------

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        return response.text or "Gemini returned an empty response."

    except Exception as e:

        return f"Gemini Error: {e}"


# ==================================================
# TEST
# ==================================================

if __name__ == "__main__":

    answer = ask_gemini(
        "Explain your role inside FileGuard AI."
    )

    print("\nFILEGUARD AI CHATBOT:")
    print(answer)
