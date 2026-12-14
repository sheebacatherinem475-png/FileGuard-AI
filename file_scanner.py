
import os
import hashlib

# Maximum upload size: 50 MB
MAX_FILE_SIZE = 50 * 1024 * 1024

# Potentially dangerous file extensions
DANGEROUS_EXTENSIONS = {
    ".exe", ".bat", ".cmd", ".ps1",
    ".vbs", ".js", ".scr", ".msi",
    ".dll", ".com", ".jar"
}


def calculate_file_hash(file_path):

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:

        for chunk in iter(lambda: file.read(4096), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def scan_file(file_path):

    extension = os.path.splitext(file_path)[1].lower()

    file_size = os.path.getsize(file_path)

    file_hash = calculate_file_hash(file_path)

    issues = []

    if file_size > MAX_FILE_SIZE:
        issues.append("File exceeds 50 MB limit")

    if extension in DANGEROUS_EXTENSIONS:
        issues.append("Potentially dangerous file extension")

    if issues:

        status = "Blocked"

    else:

        status = "Requires antivirus scan"

    return {
        "file_name": os.path.basename(file_path),
        "file_size": file_size,
        "sha256": file_hash,
        "security_status": status,
        "issues": issues
    }
