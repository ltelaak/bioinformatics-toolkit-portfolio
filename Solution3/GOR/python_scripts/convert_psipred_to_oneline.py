
from pathlib import Path

PROJECT_ROOT = next(
    p for p in Path(__file__).resolve().parents
    if (p / "Solution3").is_dir()
)

def convert_to_single_line(input_file, output_file):
    with open(input_file, 'r') as f:
        lines = f.readlines()

    current_id = ""
    current_as = []
    current_ss = []
    mode = ""

    with open(output_file, 'w') as out:
        for line in lines:
            line = line.strip()
            
            # Skip empty lines
            if not line:
                continue
            
            # When we hit a new ID, write the previous entry to the file
            if line.startswith(">"):
                if current_id:
                    out.write(f">{current_id[2:]}\nAS {''.join(current_as)}\nPS {''.join(current_ss)}\n\n")
                
                # Reset variables for the new entry
                current_id = line
                current_as = []
                current_ss = []
                mode = ""
                
            # Start collecting Amino Acid Sequence (AS)
            elif line.startswith("AS "):
                mode = "AS"
                current_as.append(line[3:])
                
            # Start collecting Secondary Structure (SS)
            elif line.startswith("SS "):
                mode = "SS"
                current_ss.append(line[3:])
                
            # Append continuation lines to the active sequence
            else:
                if mode == "AS":
                    current_as.append(line)
                elif mode == "SS":
                    current_ss.append(line)
        
        # Don't forget to write the very last entry
        if current_id:
            out.write(f"{current_id}\nAS {''.join(current_as)}\nSS {''.join(current_ss)}\n")

    print(f"Conversion complete! Check {output_file}.")

# Run the function
if __name__ == "__main__":
    convert_to_single_line(f'{PROJECT_ROOT}/Solution3/GOR/train_data/CB513.psipred', f'{PROJECT_ROOT}/Solution3/GOR/train_data/CB513_psipred.db')