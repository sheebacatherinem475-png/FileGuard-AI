
from utils.file_handler import detect_file_type

file_path = input("Enter file path: ")

result = detect_file_type(file_path)

print("\nFILE ANALYSIS RESULT")
print("--------------------")

for key, value in result.items():
    print(f"{key}: {value}")
