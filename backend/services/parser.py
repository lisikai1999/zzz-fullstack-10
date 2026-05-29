from Bio import SeqIO
from Bio.Seq import Seq
from io import StringIO
from typing import List, Tuple
import os


def parse_sequence_file(file_path: str) -> List[dict]:
    ext = os.path.splitext(file_path)[1].lower()
    fmt = "genbank" if ext in (".gb", ".gbk", ".genbank") else "fasta"

    records = []
    for record in SeqIO.parse(file_path, fmt):
        records.append({
            "id": record.id,
            "name": record.name,
            "description": record.description,
            "sequence": str(record.seq),
            "length": len(record.seq),
            "features": [
                {
                    "type": f.type,
                    "location": str(f.location),
                    "qualifiers": dict(f.qualifiers),
                }
                for f in record.features
            ] if fmt == "genbank" else [],
        })
    return records


def parse_sequence_content(content: str, filename: str) -> List[dict]:
    ext = os.path.splitext(filename)[1].lower()
    fmt = "genbank" if ext in (".gb", ".gbk", ".genbank") else "fasta"

    records = []
    for record in SeqIO.parse(StringIO(content), fmt):
        records.append({
            "id": record.id,
            "name": record.name,
            "description": record.description,
            "sequence": str(record.seq),
            "length": len(record.seq),
        })
    return records
