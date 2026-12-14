
import pandas as pd
from pathlib import Path


def analyze_file(file_path):

    # -----------------------------------------
    # 1. LOAD DATASET
    # -----------------------------------------

    extension = Path(file_path).suffix.lower()

    if extension == ".csv":
        df = pd.read_csv(file_path)

    elif extension in [".xlsx", ".xls"]:
        df = pd.read_excel(file_path)

    else:
        raise ValueError("Unsupported data format")

    # -----------------------------------------
    # 2. BASIC DATASET INFORMATION
    # -----------------------------------------

    total_rows = len(df)
    total_columns = len(df.columns)
    total_cells = total_rows * total_columns

    # -----------------------------------------
    # 3. MISSING VALUE ANALYSIS
    # -----------------------------------------

    missing_values = int(df.isnull().sum().sum())

    missing_percentage = (
        (missing_values / total_cells) * 100
        if total_cells > 0 else 0
    )

    # -----------------------------------------
    # 4. DUPLICATE ANALYSIS
    # -----------------------------------------

    duplicate_rows = int(df.duplicated().sum())

    duplicate_percentage = (
        (duplicate_rows / total_rows) * 100
        if total_rows > 0 else 0
    )

    # -----------------------------------------
    # 5. DATA QUALITY SCORE
    # -----------------------------------------

    quality_score = 100 - (
        missing_percentage + duplicate_percentage
    )

    quality_score = max(0, min(100, quality_score))

    # -----------------------------------------
    # 6. COLUMN INFORMATION
    # -----------------------------------------

    column_report = pd.DataFrame({
        "Data_Type": df.dtypes.astype(str),
        "Missing_Values": df.isnull().sum(),
        "Missing_Percentage": (
            df.isnull().sum() / total_rows * 100
            if total_rows > 0 else 0
        ),
        "Unique_Values": df.nunique()
    })

    column_report["Missing_Percentage"] = (
        column_report["Missing_Percentage"].round(2)
    )

    # -----------------------------------------
    # 7. NUMERICAL AND CATEGORICAL COLUMNS
    # -----------------------------------------

    numerical_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = df.select_dtypes(
        include=["object", "category", "bool"]
    ).columns.tolist()

    # -----------------------------------------
    # 8. DATASET SUMMARY
    # -----------------------------------------

    dataset_summary = {
        "column_names": df.columns.tolist(),
        "numerical_columns": numerical_columns,
        "categorical_columns": categorical_columns,
        "data_types": df.dtypes.astype(str).to_dict()
    }

    # -----------------------------------------
    # 9. RETURN ANALYSIS RESULTS
    # -----------------------------------------

    return {
        "dataframe": df,
        "total_rows": total_rows,
        "total_columns": total_columns,
        "total_cells": total_cells,
        "missing_values": missing_values,
        "duplicate_rows": duplicate_rows,
        "missing_percentage": round(missing_percentage, 2),
        "duplicate_percentage": round(duplicate_percentage, 2),
        "quality_score": round(quality_score, 2),
        "column_report": column_report,
        "numerical_columns": numerical_columns,
        "categorical_columns": categorical_columns,
        "dataset_summary": dataset_summary
    }
