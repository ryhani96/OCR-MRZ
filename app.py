import json
import re
import pytesseract
from PIL import Image, ImageEnhance, ImageFilter
from mrz.checker.td3 import TD3CodeChecker
from mrz.checker.td1 import TD1CodeChecker
from mrz.checker.td2 import TD2CodeChecker

# Point to your Tesseract executable if on Windows (uncomment and adjust path)
# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def extract_mrz_lines(image_path):
    """Extracts raw text from the image and isolates the MRZ lines with fuzzy matching."""
    try:
        img = Image.open(image_path)
        img = img.convert('L') # Grayscale
        img = ImageEnhance.Contrast(img).enhance(2).filter(ImageFilter.MedianFilter()) # Enhance contrast and reduce noise
        text = pytesseract.image_to_string(img)
        
        lines = text.split('\n')
        mrz_lines = []
        
        for line in lines:
            # 1. Strip hidden newlines (\r) and remove spaces
            line = line.strip().replace(' ', '')
            
            # 2. Force uppercase in case OCR read lowercase letters
            line = line.upper()
            
            # 3. Fix common OCR misreads for the filler character '<'
            line = re.sub(r'[«\[\(\{]', '<', line)
            
            # 4. Remove any stray punctuation noise (keep only A-Z, 0-9, and <)
            line = re.sub(r'[^A-Z0-9<]', '', line)
            
            # 5. Relaxed Regex: Look for a valid length string (30, 36, or 44).
            # We use length checks instead of strict regex boundaries.
            line_length = len(line)
            
            # Standard lengths: TD1 (30), TD2 (36), TD3 (44)
            # We allow a slight margin of error (e.g., 43-45) just to catch the line, 
            # though the MRZ parser will prefer exact lengths.
            if 28 <= line_length <= 46:
                # Extra sanity check: MRZ lines usually have multiple '<' characters
                if line.count('<') >= 2:
                    # If it's a bit too long due to noise, truncate to standard 44 (TD3)
                    if line_length > 44:
                        line = line[:44]
                    
                    mrz_lines.append(line)
        
        # Passports usually have 2 lines, ID cards often have 3
        if len(mrz_lines) >= 2:
            return "\n".join(mrz_lines[-2:]) # Passports (TD3) use bottom 2 lines
        elif len(mrz_lines) == 3:
            return "\n".join(mrz_lines)      # ID cards (TD1) use 3 lines
            
        return {"error": "Could not find valid MRZ lines after sanitization."}
        
    except Exception as e:
        return {"error": str(e)}


def parse_mrz_to_json(mrz_string):
    """Parses the MRZ string and returns a formatted JSON object."""
    if not mrz_string:
        return json.dumps({"error": "No valid MRZ lines found in the image."}, indent=4)

    lines = mrz_string.split('\n')
    
    try:
        # Determine document type based on line length
        if len(lines) == 2 and len(lines[0]) == 44:
            # TD3 Format (Standard Passports)
            mrz_data = TD3CodeChecker(mrz_string).fields()
        elif len(lines) == 3 and len(lines[0]) == 30:
            # TD1 Format (Standard ID Cards)
            mrz_data = TD1CodeChecker(mrz_string).fields()
        elif len(lines) == 2 and len(lines[0]) == 36:
            # TD2 Format (Other ID Documents)
            mrz_data = TD2CodeChecker(mrz_string).fields()
        else:
            return json.dumps({"error": "Unrecognized MRZ format."}, indent=4)

        # Build the final dictionary
        result = {
            "document_type": mrz_data.document_type,
            "country": mrz_data.country,
            "document_number": mrz_data.document_number,
            "surname": mrz_data.surname,
            "given_names": mrz_data.name,
            "nationality": mrz_data.nationality,
            "birth_date": mrz_date_to_iso(mrz_data.birth_date),  # Format: YYMMDD
            "sex": mrz_data.sex,
            "expiry_date": mrz_date_to_iso(mrz_data.expiry_date), # Format: YYMMDD
            "personal_number": getattr(mrz_data, 'optional_data', '')
        }
        
        return json.dumps({"status": "success", "data": result}, indent=4)

    except Exception as e:
        return json.dumps({"error": f"Failed to parse MRZ: {str(e)}"}, indent=4)

def mrz_date_to_iso(mrz_date):
    """Converts MRZ date format (YYMMDD) to ISO format (YYYY-MM-DD)."""
    if not mrz_date or len(mrz_date) != 6:
        return None
    
    year = int(mrz_date[0:2])

    month = int(mrz_date[2:4])
    day = int(mrz_date[4:6])
    import datetime

    # Simple heuristic: If year is greater than current year, assume it's 1900s, else 2000s
    current_year = datetime.datetime.now().year % 100
    if year > current_year+5:
        year += 1900
    else:
        year += 2000
    
    try:
        return f"{year:04d}-{month:02d}-{day:02d}"
    except ValueError:
        return None

# --- Example Usage ---
if __name__ == "__main__":
    # Replace with the path to your passport/ID image
    image_file = "WhatsApp Image 2026-05-12 at 16.56.10.jpeg"

    
    print("Extracting text...")
    raw_mrz = extract_mrz_lines(image_file)
    
    if isinstance(raw_mrz, dict) and "error" in raw_mrz:
        print(json.dumps(raw_mrz, indent=4))
    else:
        print("Parsing MRZ...")
        json_output = parse_mrz_to_json(raw_mrz)
        print(json_output)     