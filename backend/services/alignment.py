import numpy as np
from typing import Tuple, List, Dict


def needleman_wunsch(
    seq1: str,
    seq2: str,
    match: int = 2,
    mismatch: int = -1,
    gap: int = -2,
) -> Dict:
    n, m = len(seq1), len(seq2)
    dp = np.zeros((n + 1, m + 1), dtype=int)
    traceback = np.zeros((n + 1, m + 1), dtype=int)  # 0=none, 1=diag, 2=up, 3=left

    for i in range(1, n + 1):
        dp[i][0] = i * gap
        traceback[i][0] = 2
    for j in range(1, m + 1):
        dp[0][j] = j * gap
        traceback[0][j] = 3

    for i in range(1, n + 1):
        for j in range(1, m + 1):
            score = match if seq1[i - 1] == seq2[j - 1] else mismatch
            diag = dp[i - 1][j - 1] + score
            up = dp[i - 1][j] + gap
            left = dp[i][j - 1] + gap

            dp[i][j] = max(diag, up, left)
            if dp[i][j] == diag:
                traceback[i][j] = 1
            elif dp[i][j] == up:
                traceback[i][j] = 2
            else:
                traceback[i][j] = 3

    aligned1, aligned2, path = _traceback_global(seq1, seq2, traceback, n, m)

    return {
        "algorithm": "Needleman-Wunsch",
        "score": int(dp[n][m]),
        "aligned_seq1": aligned1,
        "aligned_seq2": aligned2,
        "dp_matrix": dp.tolist(),
        "traceback_matrix": traceback.tolist(),
        "traceback_path": path,
        "seq1_labels": list(seq1),
        "seq2_labels": list(seq2),
        "params": {"match": match, "mismatch": mismatch, "gap": gap},
    }


def _traceback_global(
    seq1: str, seq2: str, traceback: np.ndarray, i: int, j: int
) -> Tuple[str, str, List[List[int]]]:
    aligned1, aligned2 = [], []
    path = [[i, j]]

    while i > 0 or j > 0:
        if traceback[i][j] == 1:
            aligned1.append(seq1[i - 1])
            aligned2.append(seq2[j - 1])
            i -= 1
            j -= 1
        elif traceback[i][j] == 2:
            aligned1.append(seq1[i - 1])
            aligned2.append("-")
            i -= 1
        else:
            aligned1.append("-")
            aligned2.append(seq2[j - 1])
            j -= 1
        path.append([i, j])

    return "".join(reversed(aligned1)), "".join(reversed(aligned2)), list(reversed(path))


def smith_waterman(
    seq1: str,
    seq2: str,
    match: int = 2,
    mismatch: int = -1,
    gap: int = -2,
) -> Dict:
    n, m = len(seq1), len(seq2)
    dp = np.zeros((n + 1, m + 1), dtype=int)
    traceback = np.zeros((n + 1, m + 1), dtype=int)

    max_score = 0
    max_pos = (0, 0)

    for i in range(1, n + 1):
        for j in range(1, m + 1):
            score = match if seq1[i - 1] == seq2[j - 1] else mismatch
            diag = dp[i - 1][j - 1] + score
            up = dp[i - 1][j] + gap
            left = dp[i][j - 1] + gap

            dp[i][j] = max(0, diag, up, left)

            if dp[i][j] == 0:
                traceback[i][j] = 0
            elif dp[i][j] == diag:
                traceback[i][j] = 1
            elif dp[i][j] == up:
                traceback[i][j] = 2
            else:
                traceback[i][j] = 3

            if dp[i][j] > max_score:
                max_score = dp[i][j]
                max_pos = (i, j)

    aligned1, aligned2, path = _traceback_local(seq1, seq2, dp, traceback, max_pos)

    return {
        "algorithm": "Smith-Waterman",
        "score": int(max_score),
        "max_position": list(max_pos),
        "aligned_seq1": aligned1,
        "aligned_seq2": aligned2,
        "dp_matrix": dp.tolist(),
        "traceback_matrix": traceback.tolist(),
        "traceback_path": path,
        "seq1_labels": list(seq1),
        "seq2_labels": list(seq2),
        "params": {"match": match, "mismatch": mismatch, "gap": gap},
    }


def _traceback_local(
    seq1: str, seq2: str, dp: np.ndarray, traceback: np.ndarray, start: Tuple[int, int]
) -> Tuple[str, str, List[List[int]]]:
    aligned1, aligned2 = [], []
    i, j = start
    path = [[i, j]]

    while dp[i][j] > 0:
        if traceback[i][j] == 1:
            aligned1.append(seq1[i - 1])
            aligned2.append(seq2[j - 1])
            i -= 1
            j -= 1
        elif traceback[i][j] == 2:
            aligned1.append(seq1[i - 1])
            aligned2.append("-")
            i -= 1
        else:
            aligned1.append("-")
            aligned2.append(seq2[j - 1])
            j -= 1
        path.append([i, j])

    return "".join(reversed(aligned1)), "".join(reversed(aligned2)), list(reversed(path))
