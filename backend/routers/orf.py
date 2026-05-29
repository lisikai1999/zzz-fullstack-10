from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from ..services.orf import find_orfs, translate_sequence
from ..services.parser import parse_sequence_content

router = APIRouter(prefix="/api/orf", tags=["orf"])


class OrfRequest(BaseModel):
    sequence: str
    min_length: int = 100
    start_codons: List[str] = ["ATG"]


@router.post("/find")
def find_orfs_endpoint(req: OrfRequest):
    sequence = req.sequence.upper().replace(" ", "").replace("\n", "")

    if len(sequence) == 0:
        raise HTTPException(400, "Sequence cannot be empty")
    if len(sequence) > 100000:
        raise HTTPException(400, "Sequence too long (max 100000 bp)")

    valid_chars = set("ATCGN")
    if not all(c in valid_chars for c in sequence):
        raise HTTPException(400, "Invalid characters in DNA sequence (only A, T, C, G, N allowed)")

    result = find_orfs(sequence, req.min_length, req.start_codons)
    return result


@router.post("/upload")
async def upload_for_orf(file: UploadFile = File(...)):
    content = await file.read()
    text = content.decode("utf-8")
    sequences = parse_sequence_content(text, file.filename)

    if not sequences:
        raise HTTPException(400, "No sequences found in file")

    return {"sequences": sequences}


class TranslateRequest(BaseModel):
    sequence: str
    frame: int = 0


@router.post("/translate")
def translate_endpoint(req: TranslateRequest):
    if req.frame not in (0, 1, 2):
        raise HTTPException(400, "Frame must be 0, 1, or 2")
    protein = translate_sequence(req.sequence, req.frame)
    return {"protein": protein, "length": len(protein)}
