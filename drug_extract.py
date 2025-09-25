import PyPDF2
import re
import json
import os

def extract_drug_info(pdf_path, start_page=38, end_page=1475):
    # Define the fields to extract
    fields = [
        "DRUG NAME", "DRUG ACTION", "INDICATIONS AND DOSE", "CONTRA-INDICATIONS", 
        "CAUTIONS", "INTERACTIONS", "SIDE-EFFECTS", "PREGNANCY", 
        "BREAST FEEDING", "HEPATIC IMPAIRMENT", "RENAL IMPAIRMENT", 
        "MONITORING REQUIREMENTS", "MEDICINAL FORMS", 
        "PRESCRIBING AND DISPENSING INFORMATION"
    ]
    
    # Initialize list to store drug data
    drugs = []
    current_drug = {}
    current_field = None
    
    # Regex for drug name (assumes bolded or distinct formatting, e.g., all caps or specific pattern)
    drug_name_pattern = re.compile(r'^[A-Z][A-Z\s\-]+$', re.MULTILINE)
    # Regex for field headings (case-insensitive, exact match)
    field_patterns = {field: re.compile(rf'^{field}$', re.IGNORECASE | re.MULTILINE) for field in fields[1:]}
    
    # Open and read the PDF
    try:
        with open(pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            total_pages = len(reader.pages)
            
            # Validate page range
            start_page = max(1, start_page - 1)  # Convert to 0-based index
            end_page = min(total_pages, end_page)  # Ensure end_page doesn't exceed total pages
            
            # Process pages 38 to 1475
            for page_num in range(start_page, end_page):
                page = reader.pages[page_num]
                text = page.extract_text()
                if not text:
                    continue
                
                # Split text into lines for processing
                lines = text.split('\n')
                
                for line in lines:
                    line = line.strip()
                    if not line:
                        continue
                    
                    # Check for drug name
                    if drug_name_pattern.match(line):
                        # Save previous drug if exists
                        if current_drug:
                            drugs.append(current_drug)
                        # Start new drug entry
                        current_drug = {"DRUG NAME": line}
                        current_field = None
                        continue
                    
                    # Check for field headings
                    for field, pattern in field_patterns.items():
                        if pattern.match(line):
                            current_field = field
                            current_drug[current_field] = ""
                            continue
                    
                    # Append text to current field if applicable
                    if current_field and current_drug:
                        current_drug[current_field] += line + " "
                
                # Print progress
                print(f"Processed page {page_num + 1}/{end_page}")
            
            # Append the last drug
            if current_drug:
                drugs.append(current_drug)
    
    except FileNotFoundError:
        print(f"Error: {pdf_path} not found.")
        return []
    except Exception as e:
        print(f"Error processing PDF: {e}")
        return []
    
    # Clean up extracted data
    for drug in drugs:
        for field in drug:
            if field != "DRUG NAME":
                drug[field] = drug[field].strip() if field in drug else "Not specified"
    
    return drugs

def save_drug_info(drugs, output_file="bnf_drugs.json"):
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(drugs, f, indent=4, ensure_ascii=False)
        print(f"Drug information saved to {output_file}")
    except Exception as e:
        print(f"Error saving data: {e}")

def main():
    pdf_path = "BNF-833.pdf"
    drugs = extract_drug_info(pdf_path, start_page=38, end_page=1475)
    
    if drugs:
        # Save to JSON
        save_drug_info(drugs)
        
        # Print summary
        print(f"Extracted information for {len(drugs)} drugs.")
        print("Sample drug entry:")
        print(json.dumps(drugs[0], indent=4) if drugs else "No drugs extracted.")
    else:
        print("No drugs extracted.")

if __name__ == "__main__":
    main()