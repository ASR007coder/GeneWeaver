# src/report_generator.py
import csv
import os

def generate_csv_report(off_targets, output_file="off_target_report.csv"):
    """
    Takes the off-target results (list of dicts) and saves them to a CSV file.
    """
    if not off_targets:
        print("No off-targets found. Skipping report generation.")
        return None

    # Define the columns for our report
    fieldnames = ["chunk_id", "sequence", "mismatches"]
    
    try:
        with open(output_file, mode='w', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(off_targets)
            
        print(f"✅ Report successfully saved to {output_file}")
        return os.path.abspath(output_file)
        
    except Exception as e:
        print(f"❌ Error generating report: {e}")
        return None

if __name__ == "__main__":
    # Quick test data
    test_data = [
        {"chunk_id": 1, "sequence": "ACGT...", "mismatches": 1},
        {"chunk_id": 5, "sequence": "TGCA...", "mismatches": 2}
    ]
    generate_csv_report(test_data, "test_report.csv")