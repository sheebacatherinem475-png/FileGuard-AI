
import os
import json
import pandas as pd


def clean_file(
    file_path,
    remove_duplicates=True,
    fill_missing=True,
    trim_text=True
):

    # -----------------------------------------
    # STEP 1: CHECK FILE FORMAT AND LOAD DATA
    # -----------------------------------------

    extension = os.path.splitext(file_path)[1].lower()

    if extension == ".csv":
        df = pd.read_csv(file_path)

    elif extension in [".xlsx", ".xls"]:
        df = pd.read_excel(file_path)

    else:
        raise ValueError("Unsupported file format")

    # -----------------------------------------
    # STEP 2: ORIGINAL DATA INFORMATION
    # -----------------------------------------

    original_rows = len(df)
    original_columns = len(df.columns)

    original_missing = int(df.isnull().sum().sum())
    original_duplicates = int(df.duplicated().sum())

    cleaning_actions = []

    # -----------------------------------------
    # STEP 3: CLEAN COLUMN NAMES
    # -----------------------------------------

    df.columns = df.columns.astype(str).str.strip()

    cleaning_actions.append(
        "Removed unwanted spaces from column names"
    )

    # -----------------------------------------
    # STEP 4: CLEAN TEXT VALUES
    # -----------------------------------------

    if trim_text:

        text_columns = df.select_dtypes(
            include=["object", "string"]
        ).columns

        for column in text_columns:

            df[column] = df[column].apply(
                lambda value: value.strip()
                if isinstance(value, str)
                else value
            )

            df[column] = df[column].replace(
                r"^\s*$",
                pd.NA,
                regex=True
            )

        cleaning_actions.append(
            "Removed unwanted spaces and converted empty text to missing values"
        )

    # -----------------------------------------
    # STEP 5: REMOVE DUPLICATE RECORDS
    # -----------------------------------------

    duplicates_removed = 0

    if remove_duplicates:

        duplicates_removed = int(df.duplicated().sum())

        df = df.drop_duplicates().copy()

        cleaning_actions.append(
            f"Removed {duplicates_removed} duplicate rows"
        )

    # Count missing values after duplicate removal
    # This avoids counting missing values in rows
    # that have already been removed.

    missing_issues = int(df.isnull().sum().sum())

    # -----------------------------------------
    # STEP 6: HANDLE MISSING VALUES
    # -----------------------------------------

    filled_values = 0

    if fill_missing:

        for column in df.columns:

            missing_before = int(df[column].isnull().sum())

            if missing_before == 0:
                continue

            if pd.api.types.is_numeric_dtype(df[column]):

                median_value = df[column].median()

                if pd.notna(median_value):

                    df[column] = df[column].fillna(
                        median_value
                    )

            else:

                mode_value = df[column].mode(
                    dropna=True
                )

                if not mode_value.empty:

                    df[column] = df[column].fillna(
                        mode_value[0]
                    )

            missing_after = int(df[column].isnull().sum())

            filled_values += (
                missing_before - missing_after
            )

        cleaning_actions.append(
            f"Filled {filled_values} missing values using median or mode"
        )

    # -----------------------------------------
    # STEP 7: DETECT NUMERICAL OUTLIERS
    # -----------------------------------------

    outlier_report = {}

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns

    for column in numeric_columns:

        q1 = df[column].quantile(0.25)
        q3 = df[column].quantile(0.75)

        iqr = q3 - q1

        lower_limit = q1 - (1.5 * iqr)
        upper_limit = q3 + (1.5 * iqr)

        outliers = (
            (df[column] < lower_limit) |
            (df[column] > upper_limit)
        )

        outlier_report[column] = int(
            outliers.sum()
        )

    cleaning_actions.append(
        "Detected numerical outliers using IQR; no outliers were deleted"
    )

    # -----------------------------------------
    # STEP 8: SAVE CLEANED DATASET
    # -----------------------------------------

    output_folder = "data/cleaned"

    os.makedirs(
        output_folder,
        exist_ok=True
    )

    file_name = os.path.splitext(
        os.path.basename(file_path)
    )[0]

    if extension == ".xls":

        output_path = os.path.join(
            output_folder,
            "cleaned_" + file_name + ".xlsx"
        )

    else:

        output_path = os.path.join(
            output_folder,
            "cleaned_" + os.path.basename(file_path)
        )

    if extension == ".csv":

        df.to_csv(
            output_path,
            index=False
        )

    else:

        df.to_excel(
            output_path,
            index=False
        )

    # -----------------------------------------
    # STEP 9: FINAL DATA INFORMATION
    # -----------------------------------------

    final_rows = len(df)
    final_columns = len(df.columns)

    final_missing = int(
        df.isnull().sum().sum()
    )

    final_duplicates = int(
        df.duplicated().sum()
    )

    # -----------------------------------------
    # STEP 10: CLEANING PERCENTAGE
    # -----------------------------------------

    total_issues = (
        duplicates_removed + missing_issues
    )

    resolved_issues = (
        duplicates_removed + filled_values
    )

    if total_issues == 0:

        cleaning_percentage = 100.0

    else:

        cleaning_percentage = round(
            (resolved_issues / total_issues) * 100,
            2
        )

    # -----------------------------------------
    # STEP 11: GENERATE CLEANING REPORT
    # -----------------------------------------

    report = {

        "original_rows": original_rows,
        "final_rows": final_rows,

        "original_columns": original_columns,
        "final_columns": final_columns,

        "original_missing": original_missing,
        "final_missing": final_missing,

        "original_duplicates": original_duplicates,
        "final_duplicates": final_duplicates,

        "duplicates_removed": duplicates_removed,
        "missing_values_filled": filled_values,

        "total_issues": total_issues,
        "resolved_issues": resolved_issues,

        "cleaning_percentage": cleaning_percentage,

        "outlier_report": outlier_report,

        "cleaning_actions": cleaning_actions,

        "cleaned_file": output_path
    }

    # -----------------------------------------
    # STEP 12: SAVE REPORT AS JSON
    # -----------------------------------------

    report_path = os.path.join(
        output_folder,
        "cleaning_report.json"
    )

    with open(
        report_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4
        )

    return report
