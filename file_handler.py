
import os
import filetype

# Supported file extensions
SUPPORTED_EXTENSIONS = {
    ".csv",
    ".xlsx",
    ".xls",
    ".pdf",
    ".docx",
    ".txt",
    ".json",
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".zip"
}


def detect_file_type(file_path):

    # Get file extension
    extension = os.path.splitext(file_path)[1].lower()

    # Check whether extension is supported
    if extension not in SUPPORTED_EXTENSIONS:
        return {
            "status": "Rejected",
            "extension": extension,
            "message": "Unsupported file type"
        }

    # Identify actual file type using signature
    detected = filetype.guess(file_path)

    # Text-based formats need additional parsing checks
    if extension in {".csv", ".txt", ".json"}:
        return {
            "status": "Needs content validation",
            "extension": extension,
            "detected_type": detected.extension if detected else "Text-based or unknown",
            "message": "File requires format validation"
        }

    if detected is None:
        return {
            "status": "Needs inspection",
            "extension": extension,
            "detected_type": "Unknown",
            "message": "Could not verify file signature"
        }

    if detected.extension != extension.lstrip("."):
        return {
            "status": "Rejected",
            "extension": extension,
            "detected_type": detected.extension,
            "message": "File extension does not match actual file type"
        }

    return {
        "status": "Accepted for further scanning",
        "extension": extension,
        "detected_type": detected.extension,
        "message": "File type check passed"
    }
