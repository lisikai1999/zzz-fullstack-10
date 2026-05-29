from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from ..services.alignment import needleman_wunsch, smith_waterman

router = APIRouter(prefix="/api/alignment", tags=["alignment"])


class AlignmentRequest(BaseModel):
    seq1: str
    seq2: str
    algorithm: str = "nw"
    match: int = 2
    mismatch: int = -1
    gap: int = -2


@router.post("/pairwise")
def pairwise_alignment(req: AlignmentRequest):
    seq1 = req.seq1.upper().replace(" ", "").replace("\n", "")
    seq2 = req.seq2.upper().replace(" ", "").replace("\n", "")

    if len(seq1) > 5000 or len(seq2) > 5000:
        raise HTTPException(400, "Sequences too long (max 5000 bp for visualization)")

    if len(seq1) == 0 or len(seq2) == 0:
        raise HTTPException(400, "Sequences cannot be empty")

    if req.algorithm == "sw":
        result = smith_waterman(seq1, seq2, req.match, req.mismatch, req.gap)
    else:
        result = needleman_wunsch(seq1, seq2, req.match, req.mismatch, req.gap)

    return result
