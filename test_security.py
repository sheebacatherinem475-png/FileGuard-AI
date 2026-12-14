
from security.file_scanner import scan_file

file_path = input("Enter file path: ").strip().strip('"')

result = scan_file(file_path)

print("\nFILE SECURITY REPORT")
print("--------------------")

for key, value in result.items():

    print(f"{key}: {value}")
