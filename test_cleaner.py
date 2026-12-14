
from core.data_cleaner import clean_file

file_path = r"C:\Users\academytraining\Desktop\sheeba\HR\single sheet\HR-Employee-Attrition.csv"

print("\nSTARTING ADVANCED DATA CLEANING...")

report = clean_file(file_path)

print("\nADVANCED CLEANING REPORT")
print("------------------------")

for key, value in report.items():
    print(f"{key}: {value}")

print("\nCLEANING TEST COMPLETED!")
