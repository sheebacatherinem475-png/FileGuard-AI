
from core.file_analyzer import analyze_file

file_path = input("Enter CSV or Excel file path: ").strip().strip('"')

result = analyze_file(file_path)

print("\nFILE QUALITY REPORT")
print("-------------------")

print("Total Rows:", result["total_rows"])
print("Total Columns:", result["total_columns"])
print("Total Cells:", result["total_cells"])

print("Missing Values:", result["missing_values"])
print("Duplicate Rows:", result["duplicate_rows"])

print("Missing Percentage:", result["missing_percentage"], "%")
print("Duplicate Percentage:", result["duplicate_percentage"], "%")

print("Data Quality Score:", result["quality_score"], "%")

print("\nCOLUMN-WISE REPORT")
print(result["column_report"])

print("\nNUMERICAL COLUMNS")
print(result["numerical_columns"])

print("\nCATEGORICAL COLUMNS")
print(result["categorical_columns"])

print("\nDATASET SUMMARY")
print(result["dataset_summary"])

print("\nANALYSIS COMPLETED SUCCESSFULLY!")
