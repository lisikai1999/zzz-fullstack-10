from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from pydantic import BaseModel
from typing import List, Optional
from ..services.parser import parse_sequence_content
from ..services.phylo import compute_distance_matrix, upgma, neighbor_joining
import numpy as np

router = APIRouter(prefix="/api/phylo", tags=["phylogenetics"])


class PhyloRequest(BaseModel):
    sequences: List[dict]
    method: str = "upgma"


@router.post("/upload")
async def upload_for_phylo(file: UploadFile = File(...)):
    content = await file.read()
    text = content.decode("utf-8")
    sequences = parse_sequence_content(text, file.filename)

    if len(sequences) < 3:
        raise HTTPException(400, "Need at least 3 sequences for phylogenetic analysis")
    if len(sequences) > 50:
        raise HTTPException(400, "Too many sequences (max 50)")

    return {"sequences": sequences}


@router.post("/tree")
def build_tree(req: PhyloRequest):
    if len(req.sequences) < 3:
        raise HTTPException(400, "Need at least 3 sequences")

    for seq in req.sequences:
        if len(seq.get("sequence", "")) > 10000:
            raise HTTPException(400, "Individual sequences must be under 10000 bp")

    dist_matrix, labels = compute_distance_matrix(req.sequences)

    if req.method == "nj":
        result = neighbor_joining(dist_matrix, labels)
    else:
        result = upgma(dist_matrix, labels)

    return result
