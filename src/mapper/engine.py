import requests
from lxml import etree
from typing import List, Dict

from clients.ensembl import EnsemblClient
from .models import CoordinateMapping, CoordinateMappingList, GenomicLocation, ProteinLocation, ResidueMap


class MappingEngine:
    API_URL = "https://www.ebi.ac.uk/proteins/api/coordinates"
    #  https://www.ebi.ac.uk/proteins/api/coordinates?accession=P31946

    def __init__(self):
        # The engine now owns its client
        self.ensembl = EnsemblClient()

    def fetch_mappings(self, accession: List[str]) -> Dict[str, CoordinateMappingList]:
        response = requests.get(f"{self.API_URL}?accession={','.join(accession)}",
                                headers={"Accept": "application/xml"})
        response.raise_for_status()
        tree = etree.fromstring(response.content)

        mappings = {}
        if not tree:
            return {}

        for entry in tree.findall('gnEntry'):
            nsmap = entry.nsmap['ns2']

            uniprot_id = entry.find('accession').text
            entry = entry.find('gnCoordinate')

            ensembl_id = entry.attrib['ensembl_gene_id']
            genomic_locations = entry.find('genomicLocation')
            chromosome = genomic_locations.attrib['chromosome']
            reversed_strand = genomic_locations.attrib['reverse_strand'] == 'true'

            mapping = []
            for gn in genomic_locations.findall('exon'):
                # Each 'gnCoordinate' represents a genomic segment/exon
                genomic = GenomicLocation(
                    start=int(gn.find('genomeLocation').find(
                        f'{{{nsmap}}}begin').attrib['position']),
                    end=int(gn.find('genomeLocation').find(
                        f'{{{nsmap}}}end').attrib['position']),
                )
                protein = ProteinLocation(
                    start=int(gn.find('proteinLocation').find(
                        f'{{{nsmap}}}begin').attrib['position']),
                    end=int(gn.find('proteinLocation').find(
                        f'{{{nsmap}}}end').attrib['position']),
                )
                mapping.append(CoordinateMapping(genomic, protein))
            mappings[uniprot_id] = CoordinateMappingList(
                mapping, chromosome=chromosome, reversed_strand=reversed_strand, accession=uniprot_id, ensembl_id=ensembl_id)
        return mappings

    def get_full_residue_map(self, uniprot_ids: List[str]) -> List[ResidueMap]:
        """
        This is the new "orchestration" method.
        1. Fetch mappings (EBI)
        2. Fetch full sequence (Ensembl)
        3. Match them up
        """
        # 1. Get the mapping/exons for this ID
        all_mappings = self.fetch_mappings(uniprot_ids)

        # 2. Get the full sequence from Ensembl once
        for mapping in all_mappings.values():
            ensembl_id = mapping.ensembl_id
            if mapping.reversed_strand:
                start = mapping.max_end_position_in_genome
                end = mapping.min_start_position_in_genome
            else:
                start = mapping.min_start_position_in_genome
                end = mapping.max_end_position_in_genome

            truncated_dna_seq = self.ensembl.get_sequence_by_id(ensembl_id, start=start, end=end)
            print(truncated_dna_seq)
        # 3. Build the rows
        rows = []
        # Logic to iterate through protein positions and slice codons
        # from full_dna_seq using the protein_mappings offsets...
        return rows
290595