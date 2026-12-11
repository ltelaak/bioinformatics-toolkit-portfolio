
from pathlib import Path

PROJECT_ROOT = next(
    p for p in Path(__file__).resolve().parents
    if (p / "Solution3").is_dir()
)

def find_overlapping_transcripts(gff_file_path):
    transcripts = []
    
    with open(gff_file_path, 'r') as file:
        for line in file:
            if line.startswith('#'):
                continue
            
            parts = line.strip().split('\t')
            if len(parts) < 9:
                continue
                
            chrom, _, feature_type, start, end, _, strand, _, attributes = parts
            
            if feature_type == 'mRNA': 
                transcripts.append({
                    'chrom': chrom,
                    'strand': strand,
                    'start': int(start),
                    'end': int(end)
                })
                
    transcripts.sort(key=lambda x: (x['chrom'], x['strand'], x['start']))
    
    overlaps = []
    
    for i in range(len(transcripts) - 1):
        current_t = transcripts[i]
        j = i + 1
        while j < len(transcripts):
            next_t = transcripts[j]
            if current_t['chrom'] != next_t['chrom'] or current_t['strand'] != next_t['strand']:
                break
            if next_t['start'] > current_t['end']:
                break
            overlaps.append((current_t, next_t))
            j += 1
            
    return overlaps

overlaps = find_overlapping_transcripts(f'{PROJECT_ROOT}/Solution2/Assignment5/bonus/saccharomyces_cerevisiae_R64-2-1_20150113.gff')
print(f"Anzahl gefundener Überlappungen: {overlaps}")