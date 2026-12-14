
import pandas as pd
import plotly.express as px


# --------------------------------------------------
# IDENTIFY USEFUL COLUMNS
# --------------------------------------------------

def identify_chart_columns(df):

    numerical_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = df.select_dtypes(
        include=["object", "category", "string", "bool"]
    ).columns.tolist()

    # Exclude identifier-like and constant numerical columns
    useful_numerical = []

    identifier_names = [
        "id", "number", "code", "employee"
    ]

    for column in numerical_columns:

        unique_count = df[column].nunique(dropna=True)

        if unique_count <= 1:
            continue

        name = column.lower().replace("_", "").replace(" ", "")

        # Avoid likely identifier columns
        if any(word in name for word in identifier_names):
            continue

        # Avoid columns where almost every value is unique
        if len(df) > 0 and unique_count / len(df) > 0.95:
            continue

        useful_numerical.append(column)

    return useful_numerical, categorical_columns


# --------------------------------------------------
# GENERATE VISUALIZATIONS
# --------------------------------------------------

def generate_visualizations(df, max_charts=12):

    charts = {}

    if df.empty:
        return charts

    numerical_columns, categorical_columns = (
        identify_chart_columns(df)
    )

    # ----------------------------------------------
    # 1. NUMERICAL HISTOGRAMS
    # ----------------------------------------------

    for column in numerical_columns[:4]:

        fig = px.histogram(
            df,
            x=column,
            title=f"Distribution of {column}",
            template="plotly_dark",
            marginal="box",
            color_discrete_sequence=["#3B82F6"]
        )

        fig.update_layout(
            xaxis_title=column,
            yaxis_title="Frequency",
            paper_bgcolor="#111C30",
            plot_bgcolor="#111C30",
            font_color="#E5E7EB"
        )

        charts[f"histogram_{column}"] = fig

    # ----------------------------------------------
    # 2. CATEGORICAL BAR CHARTS
    # ----------------------------------------------

    for column in categorical_columns[:4]:

        counts = (
            df[column]
            .fillna("Missing")
            .astype(str)
            .value_counts()
            .head(15)
            .reset_index()
        )

        counts.columns = [column, "Count"]

        fig = px.bar(
            counts,
            x=column,
            y="Count",
            title=f"Category Distribution: {column}",
            template="plotly_dark",
            text="Count",
            color_discrete_sequence=["#8B5CF6"]
        )

        fig.update_layout(
            xaxis_title=column,
            yaxis_title="Number of Records",
            paper_bgcolor="#111C30",
            plot_bgcolor="#111C30",
            font_color="#E5E7EB"
        )

        charts[f"bar_{column}"] = fig

    # ----------------------------------------------
    # 3. CORRELATION HEATMAP
    # ----------------------------------------------

    if len(numerical_columns) >= 2:

        correlation = df[numerical_columns].corr()

        fig = px.imshow(
            correlation,
            text_auto=".2f",
            title="Numerical Feature Correlation",
            color_continuous_scale="RdBu_r",
            aspect="auto",
            zmin=-1,
            zmax=1,
            template="plotly_dark"
        )

        fig.update_layout(
            paper_bgcolor="#111C30",
            plot_bgcolor="#111C30",
            font_color="#E5E7EB"
        )

        charts["correlation_heatmap"] = fig

    # ----------------------------------------------
    # 4. MISSING VALUE CHART
    # ----------------------------------------------

    missing_counts = df.isnull().sum()

    missing_counts = missing_counts[
        missing_counts > 0
    ].sort_values(ascending=False)

    if not missing_counts.empty:

        missing_df = missing_counts.reset_index()

        missing_df.columns = [
            "Column",
            "Missing Values"
        ]

        fig = px.bar(
            missing_df,
            x="Column",
            y="Missing Values",
            title="Missing Values by Column",
            template="plotly_dark",
            text="Missing Values",
            color_discrete_sequence=["#F59E0B"]
        )

        fig.update_layout(
            paper_bgcolor="#111C30",
            plot_bgcolor="#111C30",
            font_color="#E5E7EB"
        )

        charts["missing_values"] = fig

    # ----------------------------------------------
    # 5. OUTLIER BOXPLOTS
    # ----------------------------------------------

    for column in numerical_columns[:2]:

        fig = px.box(
            df,
            y=column,
            title=f"Outlier Analysis: {column}",
            template="plotly_dark",
            points="outliers",
            color_discrete_sequence=["#06B6D4"]
        )

        fig.update_layout(
            paper_bgcolor="#111C30",
            plot_bgcolor="#111C30",
            font_color="#E5E7EB"
        )

        charts[f"boxplot_{column}"] = fig

    # ----------------------------------------------
    # 6. LIMIT TOTAL CHARTS
    # ----------------------------------------------

    charts = dict(list(charts.items())[:max_charts])

    return charts


# --------------------------------------------------
# GENERATE AI-READY CHART EXPLANATIONS
# --------------------------------------------------

def generate_chart_insights(df, charts):

    insights = []

    for chart_name in charts:

        if chart_name.startswith("histogram_"):

            column = chart_name.replace("histogram_", "")

            insights.append(
                f"Histogram of {column}: "
                f"Shows the distribution and frequency "
                f"of values in this numerical column."
            )

        elif chart_name.startswith("bar_"):

            column = chart_name.replace("bar_", "")

            insights.append(
                f"Bar chart of {column}: "
                f"Shows the frequency of different categories."
            )

        elif chart_name == "correlation_heatmap":

            insights.append(
                "Correlation heatmap: Shows relationships "
                "between numerical columns. Values closer "
                "to 1 indicate positive correlation, while "
                "values closer to -1 indicate negative correlation."
            )

        elif chart_name == "missing_values":

            insights.append(
                "Missing values chart: Shows which columns "
                "contain missing records and their counts."
            )

        elif chart_name.startswith("boxplot_"):

            column = chart_name.replace("boxplot_", "")

            insights.append(
                f"Box plot of {column}: Shows the distribution, "
                f"spread and potential outliers."
            )

    return insights
