
from core.file_analyzer import analyze_file
from core.gemini_client import ask_gemini_about_file

# HR dataset path
file_path = r"C:\Users\academytraining\Desktop\sheeba\HR\single sheet\HR-Employee-Attrition.csv"

# Analyze the file using Python
analysis = analyze_file(file_path)

print("\nFILE ANALYSIS COMPLETED!")

# Ask Gemini about the actual results
question = "Explain the data quality of this HR dataset."

answer = ask_gemini_about_file(analysis, question)

print("\nFILEGUARD AI RESPONSE:")
print(answer)
