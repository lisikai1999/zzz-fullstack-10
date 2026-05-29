import numpy as np
from typing import List, Dict, Tuple
from .alignment import needleman_wunsch


def compute_distance_matrix(sequences: List[dict]) -> Tuple[np.ndarray, List[str]]:
    n = len(sequences)
    labels = [s["id"] for s in sequences]
    dist = np.zeros((n, n))

    for i in range(n):
        for j in range(i + 1, n):
            result = needleman_wunsch(sequences[i]["sequence"], sequences[j]["sequence"])
            aligned1 = result["aligned_seq1"]
            aligned2 = result["aligned_seq2"]
            matches = sum(1 for a, b in zip(aligned1, aligned2) if a == b)
            length = max(len(aligned1), 1)
            distance = 1.0 - (matches / length)
            dist[i][j] = distance
            dist[j][i] = distance

    return dist, labels


def upgma(distance_matrix: np.ndarray, labels: List[str]) -> Dict:
    n = len(labels)
    dist = distance_matrix.copy().astype(float)

    cluster_sizes = [1] * n
    heights = [0.0] * n
    nodes = [{"name": label, "children": None, "branch_length": 0} for label in labels]

    active = list(range(n))

    while len(active) > 1:
        min_dist = float("inf")
        mi, mj = 0, 1
        for i in range(len(active)):
            for j in range(i + 1, len(active)):
                d = dist[active[i]][active[j]]
                if d < min_dist:
                    min_dist = d
                    mi, mj = i, j

        ci, cj = active[mi], active[mj]
        new_height = min_dist / 2.0

        new_node = {
            "name": f"Node_{len(nodes)}",
            "children": [
                {**nodes[ci], "branch_length": round(new_height - heights[ci], 4)},
                {**nodes[cj], "branch_length": round(new_height - heights[cj], 4)},
            ],
            "branch_length": 0,
        }
        new_id = len(nodes)
        nodes.append(new_node)
        heights.append(new_height)

        new_size_val = cluster_sizes[ci] + cluster_sizes[cj]
        cluster_sizes.append(new_size_val)

        old_size = dist.shape[0]
        new_dist = np.zeros((old_size + 1, old_size + 1))
        new_dist[:old_size, :old_size] = dist

        for k in active:
            if k != ci and k != cj:
                d = (dist[ci][k] * cluster_sizes[ci] + dist[cj][k] * cluster_sizes[cj]) / new_size_val
                new_dist[new_id][k] = d
                new_dist[k][new_id] = d

        dist = new_dist
        active.remove(ci)
        active.remove(cj)
        active.append(new_id)

    return {
        "method": "UPGMA",
        "tree": nodes[-1],
        "distance_matrix": distance_matrix.tolist(),
        "labels": labels,
    }


def neighbor_joining(distance_matrix: np.ndarray, labels: List[str]) -> Dict:
    n = len(labels)
    dist = distance_matrix.copy().astype(float)
    nodes = [{"name": label, "children": None, "branch_length": 0} for label in labels]
    active = list(range(n))

    while len(active) > 2:
        k = len(active)
        r = np.zeros(len(nodes) + 1)
        for idx in active:
            r[idx] = sum(dist[idx][j] for j in active if j != idx) / (k - 2) if k > 2 else 0

        min_q = float("inf")
        mi, mj = active[0], active[1]
        for i in range(len(active)):
            for j in range(i + 1, len(active)):
                ai, aj = active[i], active[j]
                q = dist[ai][aj] - r[ai] - r[aj]
                if q < min_q:
                    min_q = q
                    mi, mj = ai, aj

        d_ij = dist[mi][mj]
        branch_i = (d_ij + r[mi] - r[mj]) / 2.0 if d_ij > 0 else 0
        branch_j = d_ij - branch_i

        new_id = len(nodes)
        new_node = {
            "name": f"Node_{new_id}",
            "children": [
                {**nodes[mi], "branch_length": round(max(branch_i, 0), 4)},
                {**nodes[mj], "branch_length": round(max(branch_j, 0), 4)},
            ],
            "branch_length": 0,
        }
        nodes.append(new_node)

        new_size = new_id + 1
        if dist.shape[0] < new_size:
            old_size = dist.shape[0]
            new_dist = np.zeros((new_size, new_size))
            new_dist[:old_size, :old_size] = dist
            dist = new_dist

        for k_idx in active:
            if k_idx != mi and k_idx != mj:
                new_d = (dist[mi][k_idx] + dist[mj][k_idx] - d_ij) / 2.0
                dist[new_id][k_idx] = max(new_d, 0)
                dist[k_idx][new_id] = max(new_d, 0)

        active.remove(mi)
        active.remove(mj)
        active.append(new_id)

    if len(active) == 2:
        a, b = active
        final_node = {
            "name": "Root",
            "children": [
                {**nodes[a], "branch_length": round(dist[a][b] / 2, 4)},
                {**nodes[b], "branch_length": round(dist[a][b] / 2, 4)},
            ],
            "branch_length": 0,
        }
        nodes.append(final_node)

    return {
        "method": "Neighbor-Joining",
        "tree": nodes[-1],
        "distance_matrix": distance_matrix.tolist(),
        "labels": labels,
    }
