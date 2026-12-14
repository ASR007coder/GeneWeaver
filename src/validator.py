# src/validator.py
import os

def validate_fasta_file(file_path):
    """
    Validates that the FASTA file exists, is not empty, and starts with '>'.
    """
    # 1. Check if file exists
    if not os.path.exists(file_path):
        return False, "File does not exist."
        
    # 2. Check if file is empty
    if os.path.getsize(file_path) == 0:
        return False, "File is empty."
        
    # 3. Check if it's a valid FASTA format (must start with '>')
    try:
        with open(file_path, 'r') as f:
            first_char = f.read(1)
            if first_char != '>':
                return False, "Invalid FASTA format: File must start with '>'."
    except Exception as e:
        return False, f"Error reading file: {str(e)}"
        
    # If all checks pass
    return True, "File is valid."

if __name__ == "__main__":
    # Quick test
    print(validate_fasta_file("src/chr21.fasta"))