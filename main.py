import sys
import os

# Add project root directory to Python path
PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from core.data_cleaner import clean_file
import pandas as pd
from pathlib import Path

from core.file_analyzer import analyze_file
from core.visualizer import (
    generate_visualizations,
    generate_chart_insights,
    identify_chart_columns
)
from core.gemini_client import ask_gemini_about_file
import streamlit as st

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="FileGuard AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# CUSTOM DESIGN
# --------------------------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #0B1120;
    color: #E5E7EB;
}

[data-testid="stSidebar"] {
    background-color: #111C30;
    border-right: 1px solid #26344D;
}

[data-testid="stSidebar"] h1 {
    color: #60A5FA;
}

.main-title {
    font-size: 32px;
    font-weight: 700;
    color: #F8FAFC;
    margin-bottom: 5px;
}

.subtitle {
    color: #94A3B8;
    font-size: 14px;
    margin-bottom: 25px;
}

.section-title {
    color: #F1F5F9;
    font-size: 22px;
    font-weight: 600;
    margin-top: 15px;
}

.metric-card {
    background: linear-gradient(135deg, #17263D, #142033);
    border: 1px solid #263B5A;
    border-radius: 12px;
    padding: 20px;
    min-height: 125px;
}

.metric-label {
    color: #94A3B8;
    font-size: 14px;
}

.metric-value {
    color: #60A5FA;
    font-size: 28px;
    font-weight: 700;
    margin-top: 8px;
}

.metric-note {
    color: #94A3B8;
    font-size: 12px;
    margin-top: 5px;
}

.module-card {
    background-color: #142033;
    border: 1px solid #263B5A;
    border-radius: 12px;
    padding: 18px;
    min-height: 115px;
}

.module-title {
    color: #E2E8F0;
    font-size: 16px;
    font-weight: 600;
}

.module-description {
    color: #94A3B8;
    font-size: 13px;
    margin-top: 8px;
}

div.stButton > button {
    background-color: #2563EB;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 8px 18px;
}

div.stButton > button:hover {
    background-color: #1D4ED8;
    color: white;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "uploaded_file" not in st.session_state:
    st.session_state.uploaded_file = None

if "file_name" not in st.session_state:
    st.session_state.file_name = None
    if "saved_file_path" not in st.session_state:
     st.session_state.saved_file_path = None

if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None

if "dataframe" not in st.session_state:
    st.session_state.dataframe = None

if "charts" not in st.session_state:
    st.session_state.charts = {}
    if "cleaning_result" not in st.session_state:
     st.session_state.cleaning_result = None

if "cleaned_file_path" not in st.session_state:
    st.session_state.cleaned_file_path = None

if "cleaning_percentage" not in st.session_state:
    st.session_state.cleaning_percentage = None

if "original_dataframe" not in st.session_state:
    st.session_state.original_dataframe = None


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

with st.sidebar:

    st.markdown("# 🛡️ FileGuard AI")

    st.caption("INTELLIGENT FILE MANAGEMENT")

    st.divider()

    page = st.radio(
        "MAIN MENU",
        [
            "🏠 Dashboard",
            "📤 Upload & Scan",
            "🔍 File Analysis",
            "✨ Smart Cleaning",
            "📊 Visual Analytics",
            "🤖 AI Assistant",
            "📄 Reports",
            "📥 Downloads"
        ],
        label_visibility="visible"
    )

    st.divider()

    st.markdown("### 🧠 AI Engine")

    st.caption("Gemini AI integration")

    st.markdown("### ⚙️ Processing Engine")

    st.caption("Python Data Processing")

    st.divider()

    st.caption("FileGuard AI | Version 1.0")


# --------------------------------------------------
# COMMON HEADER
# --------------------------------------------------

st.markdown(
    '<div class="main-title">🛡️ FileGuard AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Intelligent File Analysis, Data Cleaning & AI Insights'
    '</div>',
    unsafe_allow_html=True
)


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if page == "🏠 Dashboard":

    st.markdown("## Dashboard Overview")

    st.write(
        "Monitor your file analysis, data quality, "
        "cleaning progress and AI-powered insights."
    )

    st.divider()

    col1, col2, col3, col4 = st.columns(4)

    metrics = [
        (col1, "📁 Files Analyzed", "—", "Awaiting analysis"),
        (col2, "💎 Data Quality", "—", "Not calculated yet"),
        (col3, "✨ Cleaning Percentage", "—", "Not calculated yet"),
        (col4, "⚠️ Issues Detected", "—", "Not calculated yet")
    ]

    for col, label, value, note in metrics:

        with col:

            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">{label}</div>
                    <div class="metric-value">{value}</div>
                    <div class="metric-note">{note}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.markdown("## Platform Modules")

    modules = [
        ("📤", "File Upload & Scan",
         "Upload supported files and validate file types."),

        ("🔍", "Data Analysis",
         "Identify missing values, duplicates and data issues."),

        ("✨", "Smart Data Cleaning",
         "Clean missing values, duplicates and formatting issues."),

        ("📊", "Visual Analytics",
         "Explore data through interactive charts and graphs."),

        ("🤖", "Gemini AI Assistant",
         "Ask questions and understand your dataset using AI."),

        ("📄", "Cleaning Reports",
         "Review cleaning actions and before-and-after results.")
    ]

    cols = st.columns(3)

    for index, (icon, title, description) in enumerate(modules):

        with cols[index % 3]:

            st.markdown(
                f"""
                <div class="module-card">
                    <div class="module-title">
                        {icon} {title}
                    </div>
                    <div class="module-description">
                        {description}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.write("")


# --------------------------------------------------
# UPLOAD & SCAN
# --------------------------------------------------

elif page == "📤 Upload & Scan":

    st.markdown("## Upload & Scan")

    st.write(
        "Upload a file to begin security validation, "
        "data analysis and cleaning."
    )

    st.divider()

    st.markdown("### 📂 Select Your File")

    uploaded_file = st.file_uploader(
        "Choose a file",
        type=[
            "csv", "xlsx", "xls",
            "pdf", "docx", "txt", "json",
            "png", "jpg", "jpeg", "webp", "zip"
        ]
    )

    if uploaded_file is not None:

        st.session_state.uploaded_file = uploaded_file
        st.session_state.file_name = uploaded_file.name

        st.success("File uploaded successfully!")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("**📄 File Name**")
            st.write(uploaded_file.name)

        with col2:
            st.markdown("**📦 File Size**")
            st.write(
                f"{uploaded_file.size / 1024:.2f} KB"
            )

        with col3:
            st.markdown("**📁 File Type**")
            st.write(uploaded_file.type or "Unknown")

        st.info(
            "File upload is complete. Security scanning "
            "and file analysis will be connected next."
        )

    else:

        st.markdown(
            """
            <div class="module-card">
                <div class="module-title">
                    🔐 Secure File Processing
                </div>
                <div class="module-description">
                    Upload CSV, Excel, PDF, Word, JSON, text,
                    image or ZIP files to start.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )


# --------------------------------------------------
# FILE ANALYSIS
# --------------------------------------------------

elif page == "🔍 File Analysis":

    st.markdown("## File Analysis")

    st.write(
        "Understand your dataset and identify data quality problems."
    )

    st.divider()

    st.markdown("### Analysis Features")

    st.markdown("""
    - Total rows and columns
    - Missing value detection
    - Duplicate record detection
    - Column-wise data quality report
    - Data quality score
    - Outlier identification
    """)

    if st.session_state.uploaded_file is None:

        st.warning("Upload a file first to begin analysis.")

    else:

        st.info(
            f"Selected file: {st.session_state.file_name}"
        )

        st.caption(
            "The analysis engine will be connected in the next integration step."
        )


#
# --------------------------------------------------
# SMART CLEANING
# --------------------------------------------------

elif page == "✨ Smart Cleaning":

    st.markdown("## Smart Data Cleaning")

    st.write(
        "Automatically detect and resolve common "
        "data quality issues."
    )

    st.divider()

    if st.session_state.uploaded_file is None:

        st.warning("Upload a dataset first.")

    else:

        st.info(
            f"Selected file: {st.session_state.file_name}"
        )

        if st.button(
            "✨ Start Automatic Cleaning",
            type="primary"
        ):

            try:

                uploaded_file = st.session_state.uploaded_file

                # Save uploaded file temporarily
                os.makedirs("data/uploads", exist_ok=True)

                file_path = os.path.join(
                    "data/uploads",
                    uploaded_file.name
                )

                with open(file_path, "wb") as file:
                    file.write(uploaded_file.getvalue())

                with st.spinner(
                    "FileGuard AI is cleaning your dataset..."
                ):

                    # Preserve original dataset
                    if uploaded_file.name.lower().endswith(".csv"):
                        original_df = pd.read_csv(file_path)
                    else:
                        original_df = pd.read_excel(file_path)

                    # Run automatic cleaning
                    report = clean_file(file_path)

                    # Save results in session state
                    st.session_state.original_dataframe = original_df

                    st.session_state.cleaning_result = report

                    st.session_state.cleaned_file_path = (
                        report["cleaned_file"]
                    )

                    st.session_state.cleaning_percentage = (
                        report["cleaning_percentage"]
                    )

                    st.session_state.saved_file_path = file_path

                st.success("Automatic cleaning completed!")

            except Exception as e:

                st.error(f"Cleaning failed: {e}")

        # Display cleaning results
        if st.session_state.cleaning_result is not None:

            report = st.session_state.cleaning_result

            st.divider()

            st.markdown("### Cleaning Results")

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Cleaning Percentage",
                f"{report['cleaning_percentage']}%"
            )

            col2.metric(
                "Issues Detected",
                report["total_issues"]
            )

            col3.metric(
                "Issues Resolved",
                report["resolved_issues"]
            )

            col4.metric(
                "Outlier Columns",
                sum(
                    count > 0
                    for count in report["outlier_report"].values()
                )
            )

            st.progress(
                report["cleaning_percentage"] / 100
            )

            st.markdown("### Before & After Comparison")

            col1, col2 = st.columns(2)

            with col1:

                st.markdown("**Original Dataset**")

                st.write(
                    "Rows:",
                    report["original_rows"]
                )

                st.write(
                    "Missing Values:",
                    report["original_missing"]
                )

                st.write(
                    "Duplicates:",
                    report["original_duplicates"]
                )

            with col2:

                st.markdown("**Cleaned Dataset**")

                st.write(
                    "Rows:",
                    report["final_rows"]
                )

                st.write(
                    "Missing Values:",
                    report["final_missing"]
                )

                st.write(
                    "Duplicates:",
                    report["final_duplicates"]
                )

            st.markdown("### Cleaning Actions")

            for action in report["cleaning_actions"]:

                st.write("✅", action)

            st.markdown("### Outlier Report")

            outlier_df = pd.DataFrame(
                list(report["outlier_report"].items()),
                columns=["Column", "Outlier Count"]
            )

            st.dataframe(
                outlier_df,
                use_container_width=True
            )

            st.markdown("### Download Cleaned Dataset")

            with open(
                report["cleaned_file"],
                "rb"
            ) as file:

                st.download_button(
                    label="📥 Download Cleaned File",
                    data=file.read(),
                    file_name=os.path.basename(
                        report["cleaned_file"]
                    ),
                    mime=(
                        "text/csv"
                        if report["cleaned_file"].endswith(".csv")
                        else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )
                )

# --------------------------------------------------
# AI ASSISTANT
# --------------------------------------------------

elif page == "🤖 AI Assistant":

    st.markdown("## Gemini AI Assistant")

    st.write(
        "Ask questions about your uploaded dataset "
        "and understand your analysis results."
    )

    st.divider()

    if st.session_state.uploaded_file is None:

        st.warning("Upload a file to start a file-based AI conversation.")

    else:

        st.info(
            f"Selected file: {st.session_state.file_name}"
        )

    st.caption(
        "Gemini AI question-and-answer integration will be connected next."
    )


# --------------------------------------------------
# REPORTS
# --------------------------------------------------

elif page == "📄 Reports":

    st.markdown("## Cleaning Reports")

    st.write(
        "Review the results of your file cleaning operations."
    )

    st.divider()

    st.markdown("""
    ### Report Information

    - Original row and column count
    - Final row and column count
    - Missing values handled
    - Duplicate records removed
    - Outlier information
    - Cleaning actions performed
    - Cleaning completion percentage
    """)

    st.info(
        "Reports will appear here after a cleaning operation is completed."
    )


# --------------------------------------------------
# DOWNLOADS
# --------------------------------------------------

elif page == "📥 Downloads":

    st.markdown("## Download Center")

    st.write(
        "Access your cleaned datasets and generated reports."
    )

    st.divider()

    st.markdown("""
    ### Available Downloads

    - Cleaned CSV files
    - Cleaned Excel files
    - Cleaning reports
    - Analysis summaries
    """)

    st.info(
        "Your downloadable files will appear here after processing."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "🛡️ FileGuard AI | Intelligent File Analysis & Cleaning Platform"
)
