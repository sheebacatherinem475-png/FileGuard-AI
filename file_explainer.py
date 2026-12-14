
import pandas as pd


def generate_file_explanation(df, file_name="Uploaded File"):

    if df is None or df.empty:
        return "The uploaded file is empty or contains no records."

    total_rows, total_columns = df.shape

    report = []

    # -----------------------------------------
    # 1. FILE OVERVIEW
    # -----------------------------------------

    report.append("COMPLETE FILE UNDERSTANDING REPORT")

    report.append(f"File Name: {file_name}")
    report.append(f"Total Records: {total_rows}")
    report.append(f"Total Columns: {total_columns}")
    report.append(f"Total Cells: {df.size}")

    report.append("\nCOLUMN NAMES:")
    report.append(", ".join(map(str, df.columns)))

    # -----------------------------------------
    # 2. COLUMN-BY-COLUMN EXPLANATION DATA
    # -----------------------------------------

    report.append("\nDETAILED COLUMN ANALYSIS")

    for column in df.columns:

        series = df[column]

        report.append(f"\nCOLUMN: {column}")

        report.append(
            f"Data Type: {series.dtype}"
        )

        report.append(
            f"Total Values: {series.count()}"
        )

        report.append(
            f"Missing Values: {series.isnull().sum()}"
        )

        report.append(
            f"Unique Values: {series.nunique(dropna=True)}"
        )

        # Sample values
        sample_values = (
            series.dropna()
            .head(5)
            .tolist()
        )

        report.append(
            f"Sample Values: {sample_values}"
        )

        # Numerical analysis
        if pd.api.types.is_numeric_dtype(series):

            report.append(
                f"Minimum: {series.min()}"
            )

            report.append(
                f"Maximum: {series.max()}"
            )

            report.append(
                f"Average: {series.mean():.2f}"
            )

            report.append(
                f"Median: {series.median()}"
            )

            report.append(
                f"Standard Deviation: {series.std():.2f}"
                if series.count() > 1
                else "Standard Deviation: Not available"
            )

        # Categorical analysis
        else:

            value_counts = (
                series.astype("string")
                .value_counts()
                .head(10)
            )

            report.append(
                f"Most Common Values:\n{value_counts.to_string()}"
            )

    # -----------------------------------------
    # 3. COMPLETE DATA QUALITY OVERVIEW
    # -----------------------------------------

    report.append("\nDATA QUALITY ANALYSIS")

    report.append(
        f"Total Missing Values: {df.isnull().sum().sum()}"
    )

    report.append(
        f"Duplicate Records: {df.duplicated().sum()}"
    )

    report.append(
        f"Completely Empty Rows: {df.isnull().all(axis=1).sum()}"
    )

    # -----------------------------------------
    # 4. NUMERICAL STATISTICS
    # -----------------------------------------

    numerical_df = df.select_dtypes(include="number")

    if not numerical_df.empty:

        report.append("\nNUMERICAL STATISTICS")

        report.append(
            numerical_df.describe().to_string()
        )

    # -----------------------------------------
    # 5. FIRST AND LAST RECORDS
    # -----------------------------------------

    report.append("\nFIRST FIVE RECORDS")

    report.append(
        df.head(5).to_string(index=False)
    )

    report.append("\nLAST FIVE RECORDS")

    report.append(
        df.tail(5).to_string(index=False)
    )

    # -----------------------------------------
    # 6. OVERALL SUMMARY
    # -----------------------------------------

    report.append("\nOVERALL DATASET SUMMARY")

    report.append(
        "The complete dataset was inspected across "
        f"all {total_rows} records and "
        f"all {total_columns} columns."
    )

    return "\n".join(report)


# -----------------------------------------
# INDIVIDUAL RECORD RETRIEVAL
# -----------------------------------------

def get_record_details(df, row_number):

    if row_number < 1 or row_number > len(df):
        return "Requested record number does not exist."

    record = df.iloc[row_number - 1]

    return (
        f"RECORD NUMBER: {row_number}\n\n"
        + record.to_string()
    )
