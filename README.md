# FileGuard AI

**An AI-Powered File Understanding, Analysis and Smart Data Cleaning Assistant**

FileGuard AI is an intelligent file analysis application designed to help users understand, analyze, visualize, and clean their datasets through an interactive AI-powered interface.

## Key Features

### 1. Complete File Understanding
- File overview and structure analysis.
- Row, column, and data type identification.
- Individual column explanations.
- Numerical and categorical analysis.
- Statistical summaries and data quality inspection.
- Dataset interpretation and observations.

### 2. AI-Powered Assistant
- Conversational interaction with uploaded datasets.
- Context-aware questions and answers.
- Follow-up questions using previous conversation history.
- Simple explanations of technical data concepts.
- Powered by Google Gemini.

### 3. Smart Data Cleaning
- Missing-value handling.
- Duplicate record detection and removal.
- Text and column-name standardization.
- Numerical outlier detection.
- Before-and-after cleaning reports.
- Downloadable cleaned datasets.

### 4. Visual Analytics
- Interactive charts and graphs.
- Numerical distribution analysis.
- Categorical data visualization.
- Correlation analysis.
- Data-driven insights.

### 5. File Security
- File handling and validation.
- Security-focused file inspection.
- Quarantine support for suspicious files.

## Technology Stack

- **Programming Language:** Python
- **Frontend:** Streamlit
- **Data Analysis:** Pandas, NumPy, Scikit-learn
- **Visualization:** Plotly
- **AI Integration:** Google Gemini API
- **File Processing:** OpenPyXL, PyPDF2, python-docx
- **Environment Management:** Python dotenv

## Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/FileGuard-AI.git
cd FileGuard-AI
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## API Configuration

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Never publish your actual API key.

## Run the Application

```bash
streamlit run app/chat_app.py
```

## Project Goal

The primary goal of FileGuard AI is to transform uploaded files into understandable information through comprehensive analysis and conversational AI, while providing data cleaning, visualization, and security-oriented file handling capabilities.

## Developer

Developed as an individual AI-powered application project.

---

**FileGuard AI — Understand Your Files. Analyze Your Data. Work Smarter.**