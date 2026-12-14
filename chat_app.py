
import os
import sys
import json
import hashlib
from pathlib import Path

import pandas as pd
import streamlit as st

# ==================================================
# 1. PROJECT PATH AND IMPORTS
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from core.file_analyzer import analyze_file
from core.file_explainer import generate_file_explanation
from core.gemini_client import ask_gemini_about_file
from core.data_cleaner import clean_file
from core.visualizer import (
    generate_visualizations,
    generate_chart_insights
)


# ==================================================
# 2. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="FileGuard AI",
    page_icon="🛡️",
    layout="wide"
)

st.markdown("""
<style>
    .stApp {
        background-color: #0b1120;
        color: #e5e7eb;
    }

    h1, h2, h3 {
        color: #f8fafc;
    }

    [data-testid="stMetric"] {
        background-color: #172033;
        padding: 16px;
        border-radius: 12px;
        border: 1px solid #263449;
    }

    [data-testid="stChatMessage"] {
        background-color: #172033;
        border-radius: 12px;
        padding: 12px;
        margin-bottom: 10px;
    }

    .project-subtitle {
        color: #94a3b8;
        font-size: 15px;
    }
</style>
""", unsafe_allow_html=True)


# ==================================================
# 3. SESSION STATE
# ==================================================

DEFAULTS = {
    "messages": [],
    "analysis_result": None,
    "file_name": None,
    "file_signature": None,
    "saved_file_path": None,
    "file_explanation_report": None,
    "cleaning_result": None,
    "cleaned_analysis": None,
    "cleaned_explanation_report": None,
    "cleaned_dataframe": None,
    "cleaned_file_path": None,
    "cleaning_status": "idle",
    "awaiting_download_confirmation": False,
    "show_download_button": False,
    "file_error": None
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==================================================
# 4. HELPER FUNCTIONS
# ==================================================

def add_message(role, content):

    st.session_state.messages.append({
        "role": role,
        "content": str(content)
    })


def get_history():

    return [
        {
            "role": message["role"],
            "content": message["content"]
        }
        for message in st.session_state.messages[-10:]
    ]


def reset_file_results():

    for key, value in DEFAULTS.items():
        st.session_state[key] = value


def resolve_project_path(file_path):

    path = Path(file_path)

    if not path.is_absolute():
        path = PROJECT_ROOT / path

    return path.resolve()


def is_yes(message):

    message = message.lower().strip()

    phrases = [
        "yes",
        "yeah",
        "yep",
        "sure",
        "okay",
        "ok",
        "please do",
        "go ahead",
        "do it",
        "proceed",
        "clean it",
        "clean the file",
        "clean my file",
        "download it",
        "download",
        "i want it"
    ]

    return message in phrases


def is_no(message):

    message = message.lower().strip()

    phrases = [
        "no",
        "nope",
        "not now",
        "cancel",
        "skip",
        "no thanks",
        "not needed",
        "i don't want it",
        "don't",
        "do not"
    ]

    return message in phrases


def is_cleaning_request(message):

    text = message.lower().strip()

    phrases = [
        "clean my file",
        "clean this file",
        "clean the file",
        "clean my dataset",
        "clean this dataset",
        "clean the dataset",
        "clean it",
        "clean the data",
        "perform cleaning",
        "start cleaning",
        "remove duplicates",
        "remove duplicate rows",
        "fill missing values",
        "handle missing values",
        "fix missing values",
        "apply data cleaning"
    ]

    return any(phrase in text for phrase in phrases)


# ==================================================
# 5. CLEANING SUMMARY
# ==================================================

def build_cleaning_summary(report):

    return f"""
### Actual Python Cleaning Results

| Metric | Result |
|---|---:|
| Original rows | {report.get('original_rows')} |
| Final rows | {report.get('final_rows')} |
| Original columns | {report.get('original_columns')} |
| Final columns | {report.get('final_columns')} |
| Missing values before | {report.get('original_missing')} |
| Missing values after | {report.get('final_missing')} |
| Original duplicate rows | {report.get('original_duplicates')} |
| Duplicate rows removed | {report.get('duplicates_removed')} |
| Remaining duplicate rows | {report.get('final_duplicates')} |
| Missing values filled | {report.get('missing_values_filled')} |
| Cleaning percentage | {report.get('cleaning_percentage')}% |

**Cleaning actions:**

{chr(10).join('- ' + str(action) for action in report.get('cleaning_actions', []))}

**Important:** Numerical outliers were detected using the IQR method.
Outliers were NOT deleted.
"""


# ==================================================
# 6. PERFORM SMART CLEANING
# ==================================================

def perform_cleaning():

    try:

        st.session_state.cleaning_status = "processing"

        original_path = st.session_state.saved_file_path

        # Run existing cleaning function
        report = clean_file(
            original_path,
            remove_duplicates=True,
            fill_missing=True,
            trim_text=True
        )

        cleaned_path = resolve_project_path(
            report["cleaned_file"]
        )

        if not cleaned_path.exists():
            raise FileNotFoundError(
                "Cleaned file was not created."
            )

        # Analyze cleaned dataset
        cleaned_analysis = analyze_file(
            str(cleaned_path)
        )

        cleaned_df = cleaned_analysis["dataframe"]

        # Generate cleaned dataset explanation
        cleaned_explanation = generate_file_explanation(
            cleaned_df,
            "Cleaned_" + st.session_state.file_name
        )

        # Store results
        st.session_state.cleaning_result = report
        st.session_state.cleaned_analysis = cleaned_analysis
        st.session_state.cleaned_dataframe = cleaned_df
        st.session_state.cleaned_file_path = str(cleaned_path)
        st.session_state.cleaned_explanation_report = cleaned_explanation

        st.session_state.cleaning_status = "completed"

        summary = build_cleaning_summary(report)

        add_message(
            "assistant",
            "Your dataset has been cleaned successfully.\n\n" + summary
        )

        # Ask Gemini to explain verified cleaning results
        question = f"""
Explain the actual cleaning results in simple English.

Use these verified Python results:

{summary}

Explain the cleaned dataset using its actual analysis.

Cover:
1. What changed.
2. What was not changed.
3. Remaining data-quality issues.
4. Outlier detection.
5. Important observations.

Do not invent statistics.
Do not claim outliers were removed.
"""

        answer = ask_gemini_about_file(
            cleaned_analysis,
            question,
            conversation_history=get_history(),
            explanation_report=cleaned_explanation
        )

        add_message("assistant", answer)

        add_message(
            "assistant",
            "Would you like to download your cleaned dataset?"
        )

        st.session_state.awaiting_download_confirmation = True
        st.session_state.show_download_button = False

    except Exception as error:

        st.session_state.cleaning_status = "failed"

        add_message(
            "assistant",
            f"Cleaning could not be completed.\n\nError: {error}"
        )


# ==================================================
# 7. FILTERING FUNCTION
# ==================================================

def apply_filters(
    df,
    category_column,
    selected_categories,
    numeric_column,
    numeric_range
):

    filtered_df = df.copy()

    # Categorical filter
    if category_column and selected_categories is not None:

        filtered_df = filtered_df[
            filtered_df[category_column]
            .fillna("Missing")
            .astype(str)
            .isin(selected_categories)
        ]

    # Numerical filter
    if numeric_column and numeric_range is not None:

        minimum, maximum = numeric_range

        filtered_df = filtered_df[
            filtered_df[numeric_column].between(
                minimum,
                maximum,
                inclusive="both"
            )
        ]

    return filtered_df


# ==================================================
# 8. KPI CARDS
# ==================================================

def show_kpi_cards(df):

    total_records = len(df)
    total_columns = len(df.columns)
    missing_values = int(df.isnull().sum().sum())
    duplicate_rows = int(df.duplicated().sum())

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Total Records",
            f"{total_records:,}"
        )

    with col2:
        st.metric(
            "Total Columns",
            f"{total_columns:,}"
        )

    with col3:
        st.metric(
            "Missing Values",
            f"{missing_values:,}"
        )

    with col4:
        st.metric(
            "Duplicate Rows",
            f"{duplicate_rows:,}"
        )


# ==================================================
# 9. HEADER
# ==================================================

st.title("🛡️ FileGuard AI")

st.markdown(
    '<p class="project-subtitle">'
    'AI-powered file understanding, smart data cleaning '
    'and interactive visual analytics.'
    '</p>',
    unsafe_allow_html=True
)

st.divider()


# ==================================================
# 10. SIDEBAR
# ==================================================

with st.sidebar:

    st.title("FileGuard AI")

    if st.button(
        "＋ New Chat",
        use_container_width=True
    ):

        st.session_state.messages = []
        st.session_state.cleaning_status = "idle"
        st.session_state.awaiting_download_confirmation = False
        st.session_state.show_download_button = False

        st.rerun()

    st.divider()

    st.subheader("Upload your file")

    uploaded_file = st.file_uploader(
        "Choose CSV or Excel file",
        type=["csv", "xlsx", "xls"]
    )

    if uploaded_file is not None:

        file_bytes = uploaded_file.getvalue()

        signature = hashlib.md5(
            uploaded_file.name.encode("utf-8") + file_bytes
        ).hexdigest()

        if signature != st.session_state.file_signature:

            reset_file_results()

            st.session_state.file_signature = signature
            st.session_state.file_name = uploaded_file.name

            try:

                upload_folder = (
                    PROJECT_ROOT / "data" / "uploads"
                )

                upload_folder.mkdir(
                    parents=True,
                    exist_ok=True
                )

                saved_path = upload_folder / uploaded_file.name

                with open(saved_path, "wb") as file:
                    file.write(file_bytes)

                st.session_state.saved_file_path = str(saved_path)

                with st.spinner(
                    "Understanding your uploaded file..."
                ):

                    analysis = analyze_file(str(saved_path))

                    df = analysis["dataframe"]

                    explanation_report = generate_file_explanation(
                        df,
                        uploaded_file.name
                    )

                    st.session_state.analysis_result = analysis

                    st.session_state.file_explanation_report = (
                        explanation_report
                    )

                    add_message(
                        "assistant",
                        f"I have received **{uploaded_file.name}**. "
                        "I am analyzing its actual contents, columns, "
                        "statistics and data quality."
                    )

                    initial_question = """
Explain this uploaded dataset completely.

Cover:
1. What the file contains.
2. Dataset structure and dimensions.
3. Every column individually.
4. Data types and actual values.
5. Numerical statistics.
6. Categories and distributions.
7. Missing values and duplicate records.
8. Patterns supported by the data.
9. Overall interpretation.

Use the supplied analysis and explanation.
Use simple English.
Do not invent information.
"""

                    answer = ask_gemini_about_file(
                        analysis,
                        initial_question,
                        conversation_history=get_history(),
                        explanation_report=explanation_report
                    )

                    add_message("assistant", answer)

            except Exception as error:

                st.session_state.file_error = str(error)

                add_message(
                    "assistant",
                    f"I could not analyze this file: {error}"
                )

            st.rerun()

    if st.session_state.file_name:

        st.divider()

        st.subheader("Current file")

        st.write("📄", st.session_state.file_name)

        st.caption("AI Engine: Gemini 2.5 Flash")
        st.caption("Processing: Python + Pandas")
        st.caption("Charts: Plotly")


# ==================================================
# 11. CHECK FILE AND DEFINE ANALYSIS
# ==================================================

if st.session_state.analysis_result is None:

    st.info(
        "Upload a CSV or Excel file to begin."
    )

    st.markdown("""
    ### FileGuard AI features

    - Understand your uploaded files.
    - Explain every column and its actual values.
    - Analyze statistics and data quality.
    - Answer questions about your dataset.
    - Clean data after your permission.
    - Explain cleaning results.
    - Explore interactive visual analytics.
    """)

    st.stop()


# IMPORTANT: DEFINE ANALYSIS HERE
analysis = st.session_state.analysis_result


# ==================================================
# 12. TWO MAIN TABS
# ==================================================

chat_tab, analytics_tab = st.tabs([
    "💬 AI Chat",
    "📊 Visual Analytics"
])


# ==================================================
# 13. AI CHAT
# ==================================================

with chat_tab:

    st.subheader("Chat with your file")

    st.caption(
        "Ask questions, understand your dataset, "
        "or request smart data cleaning."
    )

    # Display conversation
    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # ----------------------------------------------
    # CLEANED FILE DOWNLOAD
    # ----------------------------------------------

    if st.session_state.show_download_button:

        cleaned_path = st.session_state.cleaned_file_path

        if cleaned_path and Path(cleaned_path).exists():

            with open(cleaned_path, "rb") as file:

                st.download_button(
                    label="⬇️ Download Cleaned Dataset",
                    data=file.read(),
                    file_name=Path(cleaned_path).name,
                    mime=(
                        "text/csv"
                        if Path(cleaned_path).suffix.lower() == ".csv"
                        else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    ),
                    use_container_width=True
                )

    # ----------------------------------------------
    # CHAT INPUT
    # ----------------------------------------------

    with st.form(
        "fileguard_chat_form",
        clear_on_submit=True
    ):

        user_question = st.text_input(
            "Message FileGuard AI",
            placeholder="Ask about your file or request cleaning..."
        )

        send_button = st.form_submit_button(
            "Send",
            use_container_width=True
        )

    if send_button and user_question.strip():

        question = user_question.strip()
        lower_question = question.lower().strip()

        add_message("user", question)

        # ==========================================
        # CLEANING CONFIRMATION
        # ==========================================

        if st.session_state.cleaning_status == "awaiting_confirmation":

            if is_yes(lower_question):

                add_message(
                    "assistant",
                    "Permission received. I am cleaning your dataset now."
                )

                with st.spinner("Cleaning your dataset..."):
                    perform_cleaning()

            elif is_no(lower_question):

                st.session_state.cleaning_status = "idle"

                add_message(
                    "assistant",
                    "No problem. Your original dataset remains unchanged. "
                    "You can continue asking questions."
                )

            else:

                add_message(
                    "assistant",
                    "Please reply **Yes** to clean the dataset or **No** "
                    "to keep the original dataset unchanged."
                )

        # ==========================================
        # DOWNLOAD CONFIRMATION
        # ==========================================

        elif st.session_state.awaiting_download_confirmation:

            if is_yes(lower_question):

                st.session_state.awaiting_download_confirmation = False
                st.session_state.show_download_button = True

                add_message(
                    "assistant",
                    "Your cleaned dataset is ready. "
                    "Use the download button above to save it."
                )

            elif is_no(lower_question):

                st.session_state.awaiting_download_confirmation = False
                st.session_state.show_download_button = False

                add_message(
                    "assistant",
                    "No problem. Your cleaned dataset is still available. "
                    "You can continue chatting."
                )

            else:

                add_message(
                    "assistant",
                    "Would you like to download the cleaned dataset? "
                    "Please reply Yes or No."
                )

        # ==========================================
        # CLEANING REQUEST
        # ==========================================

        elif is_cleaning_request(question):

            if st.session_state.cleaning_status == "completed":

                add_message(
                    "assistant",
                    "This dataset has already been cleaned. "
                    "You can ask me questions about the cleaned dataset."
                )

            else:

                st.session_state.cleaning_status = "awaiting_confirmation"

                add_message(
                    "assistant",
                    "I can clean your dataset by trimming unwanted spaces, "
                    "removing duplicate rows, filling missing values and "
                    "detecting numerical outliers.\n\n"
                    "**Note:** Outliers will be detected but not deleted.\n\n"
                    "Would you like me to clean this file? Reply **Yes** or **No**."
                )

        # ==========================================
        # NORMAL QUESTIONS
        # ==========================================

        else:

            use_cleaned = (
                st.session_state.cleaned_analysis is not None
                and any(
                    word in lower_question
                    for word in [
                        "cleaned data",
                        "cleaned dataset",
                        "after cleaning",
                        "cleaned file",
                        "after clean"
                    ]
                )
            )

            use_original = any(
                word in lower_question
                for word in [
                    "original data",
                    "original dataset",
                    "before cleaning",
                    "original file",
                    "before clean"
                ]
            )

            if use_cleaned and not use_original:

                selected_analysis = st.session_state.cleaned_analysis

                selected_report = (
                    st.session_state.cleaned_explanation_report
                )

                context = (
                    "Answer using the CLEANED dataset only. "
                    "Do not mix original dataset statistics into the answer."
                )

            else:

                selected_analysis = st.session_state.analysis_result

                selected_report = (
                    st.session_state.file_explanation_report
                )

                context = (
                    "Answer using the ORIGINAL uploaded dataset. "
                    "Do not assume that cleaning has changed it."
                )

            with st.spinner("FileGuard AI is thinking..."):

                answer = ask_gemini_about_file(
                    selected_analysis,
                    question + "\n\n" + context,
                    conversation_history=get_history(),
                    explanation_report=selected_report
                )

            add_message("assistant", answer)

        st.rerun()


# ==================================================
# 14. VISUAL ANALYTICS
# ==================================================

with analytics_tab:

    st.subheader("Interactive Visual Analytics")

    st.caption(
        "Explore your dataset using KPI cards, parameter slicers "
        "and dynamically generated charts."
    )

    # ----------------------------------------------
    # SELECT DATASET
    # ----------------------------------------------

    dataset_options = ["Original Dataset"]

    if st.session_state.cleaned_dataframe is not None:

        dataset_options.append("Cleaned Dataset")

    selected_dataset = st.radio(
        "Choose dataset",
        dataset_options,
        horizontal=True,
        key="visual_dataset_choice"
    )

    if selected_dataset == "Cleaned Dataset":

        base_df = st.session_state.cleaned_dataframe.copy()

    else:

        base_df = analysis["dataframe"].copy()

    # ----------------------------------------------
    # DATASET KPI CARDS
    # ----------------------------------------------

    st.markdown("### Dataset KPIs")

    show_kpi_cards(base_df)

    st.divider()

    # ----------------------------------------------
    # PARAMETER SLICERS
    # ----------------------------------------------

    st.markdown("### Parameter Slicers")

    categorical_columns = base_df.select_dtypes(
        include=["object", "category", "string", "bool"]
    ).columns.tolist()

    numerical_columns = base_df.select_dtypes(
        include="number"
    ).columns.tolist()

    category_column = None
    selected_categories = None
    numeric_column = None
    numeric_range = None

    with st.expander(
        "Configure Data Filters",
        expanded=True
    ):

        # Categorical filter
        if categorical_columns:

            category_column = st.selectbox(
                "Select categorical parameter",
                ["None"] + categorical_columns,
                key="category_slicer"
            )

            if category_column != "None":

                category_values = (
                    base_df[category_column]
                    .fillna("Missing")
                    .astype(str)
                    .unique()
                    .tolist()
                )

                if len(category_values) <= 100:

                    selected_categories = st.multiselect(
                        f"Filter {category_column}",
                        options=category_values,
                        default=category_values,
                        key="category_values_slicer"
                    )

                else:

                    st.warning(
                        f"{category_column} contains more than 100 "
                        "unique values. Select another column."
                    )

                    category_column = None

        else:

            st.info(
                "No categorical columns are available for filtering."
            )

        st.divider()

        # Numerical filter
        if numerical_columns:

            numeric_column = st.selectbox(
                "Select numerical parameter",
                ["None"] + numerical_columns,
                key="numeric_slicer"
            )

            if numeric_column != "None":

                numeric_series = base_df[numeric_column].dropna()

                if not numeric_series.empty:

                    minimum = float(numeric_series.min())
                    maximum = float(numeric_series.max())

                    if minimum < maximum:

                        step = (
                            1.0
                            if pd.api.types.is_integer_dtype(
                                base_df[numeric_column]
                            )
                            else (maximum - minimum) / 100
                        )

                        numeric_range = st.slider(
                            f"Select range for {numeric_column}",
                            min_value=minimum,
                            max_value=maximum,
                            value=(minimum, maximum),
                            step=step,
                            key="numeric_range_slicer"
                        )

                    else:

                        st.info(
                            f"{numeric_column} has only one distinct "
                            "non-missing value. No range filter is needed."
                        )

        else:

            st.info(
                "No numerical columns are available for filtering."
            )

    # ----------------------------------------------
    # APPLY SELECTED FILTERS
    # ----------------------------------------------

    filtered_df = apply_filters(
        base_df,
        category_column,
        selected_categories,
        numeric_column,
        numeric_range
    )

    st.divider()

    # ----------------------------------------------
    # FILTERED DATASET KPIs
    # ----------------------------------------------

    st.markdown("### Filtered Dataset Overview")

    show_kpi_cards(filtered_df)

    st.caption(
        f"Showing {len(filtered_df):,} of {len(base_df):,} records."
    )

    # ----------------------------------------------
    # GENERATE DYNAMIC CHARTS
    # ----------------------------------------------

    st.markdown("### Dynamic Charts")

    if filtered_df.empty:

        st.warning(
            "No records match the selected filters. "
            "Change the slicer selections to see charts."
        )

    else:

        with st.spinner(
            "Generating charts from filtered data..."
        ):

            charts = generate_visualizations(
                filtered_df,
                max_charts=12
            )

            insights = generate_chart_insights(
                filtered_df,
                charts
            )

        if charts:

            chart_items = list(charts.items())

            for index in range(0, len(chart_items), 2):

                chart_columns = st.columns(2)

                for offset, column_container in enumerate(chart_columns):

                    chart_index = index + offset

                    if chart_index >= len(chart_items):
                        break

                    chart_name, chart = chart_items[chart_index]

                    with column_container:

                        st.markdown(
                            f"#### {chart_name.replace('_', ' ').title()}"
                        )

                        st.plotly_chart(
                            chart,
                            use_container_width=True,
                            key=f"chart_{chart_name}"
                        )

        else:

            st.info(
                "No suitable charts could be generated for this dataset."
            )

        # ------------------------------------------
        # CHART INSIGHTS
        # ------------------------------------------

        st.divider()

        st.markdown("### Chart Insights")

        if insights:

            for insight in insights:

                st.markdown(f"- {insight}")

        else:

            st.info("No chart insights are available.")

        # ------------------------------------------
        # FILTERED DATA PREVIEW
        # ------------------------------------------

        with st.expander("View Filtered Records"):

            st.dataframe(
                filtered_df.head(100),
                use_container_width=True
            )


# ==================================================
# 15. FOOTER
# ==================================================

st.divider()

st.caption(
    "FileGuard AI | AI File Understanding | Smart Data Cleaning "
    "| Interactive Visual Analytics"
)
