from Bio.Seq import Seq
from typing import List, Dict

CODON_TABLE = {
    "TTT": "F", "TTC": "F", "TTA": "L", "TTG": "L",
    "CTT": "L", "CTC": "L", "CTA": "L", "CTG": "L",
    "ATT": "I", "ATC": "I", "ATA": "I", "ATG": "M",
    "GTT": "V", "GTC": "V", "GTA": "V", "GTG": "V",
    "TCT": "S", "TCC": "S", "TCA": "S", "TCG": "S",
    "CCT": "P", "CCC": "P", "CCA": "P", "CCG": "P",
    "ACT": "T", "ACC": "T", "ACA": "T", "ACG": "T",
    "GCT": "A", "GCC": "A", "GCA": "A", "GCG": "A",
    "TAT": "Y", "TAC": "Y", "TAA": "*", "TAG": "*",
    "CAT": "H", "CAC": "H", "CAA": "Q", "CAG": "Q",
    "AAT": "N", "AAC": "N", "AAA": "K", "AAG": "K",
    "GAT": "D", "GAC": "D", "GAA": "E", "GAG": "E",
    "TGT": "C", "TGC": "C", "TGA": "*", "TGG": "W",
    "CGT": "R", "CGC": "R", "CGA": "R", "CGG": "R",
    "AGT": "S", "AGC": "S", "AGA": "R", "AGG": "R",
    "GGT": "G", "GGC": "G", "GGA": "G", "GGG": "G",
}

STOP_CODONS = {"TAA", "TAG", "TGA"}

CONSERVED_DOMAINS = [
    {"name": "ATP-binding motif (P-loop)", "pattern": "GXXXXGK[ST]", "regex": r"G.{4}GK[ST]"},
    {"name": "Zinc finger C2H2", "pattern": "CX2-4CX12HX3-5H", "regex": r"C.{2,4}C.{12}H.{3,5}H"},
    {"name": "WD40 repeat", "pattern": "GH..WD", "regex": r"GH..WD"},
    {"name": "EF-hand calcium binding", "pattern": "DxDxDxxxxxxE", "regex": r"D.D.D.{6}E"},
    {"name": "Helix-turn-helix", "pattern": "XXAAXXLXXXG", "regex": r".{2}[A].{2}[L].{3}[G]"},
]


def find_orfs(
    sequence: str,
    min_length: int = 100,
    start_codons: List[str] = None,
) -> Dict:
    if start_codons is None:
        start_codons = ["ATG"]

    sequence = sequence.upper().replace(" ", "").replace("\n", "")
    orfs = []

    for strand, nuc_seq in [("+", sequence), ("-", str(Seq(sequence).reverse_complement()))]:
        for frame in range(3):
            i = frame
            while i < len(nuc_seq) - 2:
                codon = nuc_seq[i:i + 3]
                if codon in start_codons:
                    orf_start = i
                    protein = []
                    j = i
                    while j < len(nuc_seq) - 2:
                        c = nuc_seq[j:j + 3]
                        if len(c) < 3:
                            break
                        aa = CODON_TABLE.get(c, "X")
                        if aa == "*":
                            break
                        protein.append(aa)
                        j += 3

                    orf_length = j - orf_start
                    if orf_length >= min_length:
                        protein_seq = "".join(protein)
                        domains = _find_conserved_domains(protein_seq)

                        if strand == "+":
                            genome_start = orf_start
                            genome_end = j + 3
                        else:
                            genome_start = len(sequence) - j - 3
                            genome_end = len(sequence) - orf_start

                        orfs.append({
                            "strand": strand,
                            "frame": frame + 1,
                            "start": genome_start,
                            "end": genome_end,
                            "length_nt": orf_length,
                            "length_aa": len(protein_seq),
                            "protein": protein_seq,
                            "nucleotide": nuc_seq[orf_start:j + 3],
                            "domains": domains,
                        })
                    i = j + 3
                else:
                    i += 3

    orfs.sort(key=lambda x: x["length_nt"], reverse=True)

    return {
        "sequence_length": len(sequence),
        "total_orfs": len(orfs),
        "orfs": orfs,
        "min_length_filter": min_length,
    }


def _find_conserved_domains(protein: str) -> List[Dict]:
    import re
    found = []
    for domain in CONSERVED_DOMAINS:
        for m in re.finditer(domain["regex"], protein):
            found.append({
                "name": domain["name"],
                "pattern": domain["pattern"],
                "start": m.start(),
                "end": m.end(),
                "match": m.group(),
            })
    return found


def translate_sequence(sequence: str, frame: int = 0) -> str:
    sequence = sequence.upper().replace(" ", "").replace("\n", "")
    protein = []
    for i in range(frame, len(sequence) - 2, 3):
        codon = sequence[i:i + 3]
        if len(codon) == 3:
            protein.append(CODON_TABLE.get(codon, "X"))
    return "".join(protein)
