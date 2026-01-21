import argparse
import sys
from mapper import MappingEngine

def main():
    parser = argparse.ArgumentParser(description="dna2aa: Map DNA coords to Protein residues.")
    parser.add_argument("accession", type=str, help="UniProt Accession (e.g., P31946)")
    
    # group = parser.add_mutually_exclusive_group(required=True)
    # group.add_argument("--dna", type=int, help="Genomic position to map to protein")
    # group.add_argument("--aa", type=int, help="Protein residue to map to genome")

    args = parser.parse_args()
    engine = MappingEngine()
    accession_list = args.accession.split(',')
    # try:
    mappings = engine.get_full_residue_map(accession_list)
    

    for acc, mapping_list in mappings.items():
        print(f"Mappings for {acc}:")
        for mapping in mapping_list.mappings:
            print(f"  Ensembl ID: {mapping.ensembl_id}")
            print(f"    Genomic: {mapping.genomic.chromosome}:{mapping.genomic.start}-{mapping.genomic.end}")
            print(f"    Protein: {mapping.protein.begin}-{mapping.protein.end}")

if __name__ == "__main__":
    main()