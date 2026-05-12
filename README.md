# OCR-MRZ

OCR-MRZ is a Python application that extracts and parses Machine Readable Zone (MRZ) data from passport and ID card images using Optical Character Recognition (OCR).

## Features

- **OCR Text Extraction**: Uses Tesseract OCR via pytesseract to extract text from images
- **MRZ Format Detection**: Automatically identifies MRZ format (TD1, TD2, or TD3)
- **Robust Parsing**: Handles common OCR errors and character misreads
- **Multiple Document Support**: 
  - TD3 Format (Standard Passports) - 2 lines, 44 characters each
  - TD1 Format (Standard ID Cards) - 3 lines, 30 characters each
  - TD2 Format (Other ID Documents) - 2 lines, 36 characters each
- **JSON Output**: Returns parsed MRZ data in structured JSON format

## Installation

### Prerequisites

- Python 3.7+
- Tesseract-OCR (system dependency)

### Install Tesseract

**Linux (Debian/Ubuntu):**
```bash
sudo apt-get install tesseract-ocr
```

**macOS:**
```bash
brew install tesseract
```

**Windows:**
Download and install from: https://github.com/UB-Mannheim/tesseract/wiki

### Install Python Dependencies

```bash
pip install -r requirements.txt
```

## Usage

```python
from app import extract_mrz_lines, parse_mrz_to_json

# Extract MRZ lines from an image
image_path = "path/to/document.jpg"
raw_mrz = extract_mrz_lines(image_path)

# Parse MRZ data to JSON
json_output = parse_mrz_to_json(raw_mrz)
print(json_output)
```

## Output Example

```json
{
    "status": "success",
    "data": {
        "document_type": "P",
        "country": "USA",
        "document_number": "00000000",
        "surname": "SMITH",
        "given_names": "JOHN",
        "nationality": "USA",
        "birth_date": "1990-01-15",
        "sex": "M",
        "expiry_date": "2030-12-31",
        "personal_number": ""
    }
}
```

## Configuration

For **Windows users**, uncomment and adjust the Tesseract path in `app.py`:
```python
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

## Technical Details

### Image Processing Pipeline

1. Convert image to grayscale
2. Enhance contrast for better OCR accuracy
3. Apply median filter to reduce noise
4. Extract text using Tesseract OCR

### MRZ Data Validation

- Checks for valid line lengths (TD1: 30, TD2: 36, TD3: 44 characters)
- Validates character set (A-Z, 0-9, and filler character '<')
- Uses cryptographic checksums to verify document authenticity
- Requires minimum 2 '<' characters per line

## Dependencies

- **pytesseract** - Python wrapper for Tesseract OCR
- **pillow** - Image processing library
- **mrz** - MRZ parsing and validation library

## License

MIT


