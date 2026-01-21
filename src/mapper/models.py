from dataclasses import dataclass

@dataclass
class GenomicLocation:
    start: int
    end: int

@dataclass
class ProteinLocation:
    start: int
    end: int

@dataclass
class CoordinateMapping:
    genomic: GenomicLocation
    protein: ProteinLocation

    def contains_genomic(self, pos: int) -> bool:
        return self.genomic.start <= pos <= self.genomic.end

    def contains_protein(self, pos: int) -> bool:
        return self.protein.start <= pos <= self.protein.end

from dataclasses import dataclass

@dataclass
class ResidueMap:
    # Protein Information
    uniprot_id: str      
    aa_position: int     
    aa_type: str         
    
    # Genomic Information
    ensembl_gene_id: str 
    chromosome: str      
    genomic_start: int   
    genomic_end: int     
    codon: str           

@dataclass
class CoordinateMappingList:
    mappings: list[CoordinateMapping]
    accession: str
    ensembl_id: str
    chromosome: str
    reversed_strand: bool

    @property
    def min_start_position_in_genome(self) -> int:
        """Return the minimum start position across all mappings."""
        return min(mapping.genomic.start for mapping in self.mappings)
    
    @property
    def max_end_position_in_genome(self) -> int:
        """Return the maximum end position across all mappings."""
        return max(mapping.genomic.end for mapping in self.mappings)
    
    def __post_init__(self):
        """Validate that end position of each item <= start position of next item."""
        for i in range(len(self.mappings) - 1):
            current_end = self.mappings[i].genomic.end
            next_start = self.mappings[i + 1].genomic.start
            if not self.reversed_strand and current_end > next_start:
                raise ValueError(
                    f"Invalid mapping order: item {i} ends at {current_end} "
                    f"but item {i + 1} starts at {next_start}"
                )
            if self.reversed_strand and current_end < next_start:
                raise ValueError(
                    f"Invalid mapping order on reversed strand: item {i} ends at {current_end} "
                    f"but item {i + 1} starts at {next_start}"
                )
    
