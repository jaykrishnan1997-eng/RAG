#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   recall.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: jkrishna <jkrishna@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/10 13:44:49 by jkrishna            #+#    #+#            #
#   Updated: 2026/12/17 10:08:55 by jkrishna           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

from ..Base.model import MinimalSource


def iou(
    result_unit: MinimalSource,
    ground_truth_unit: MinimalSource
) -> float:
    """Compute the overlap of two ranges.

    Args:
        result_unit: Retrieved source.
        ground_truth_unit: Correct source.

    Returns:
        Intersection over union.
    """
    s1 = result_unit.first_character_index
    s2 = ground_truth_unit.first_character_index
    e1 = result_unit.last_character_index
    e2 = ground_truth_unit.last_character_index

    overlap = max(0, min(e1, e2) - max(s1, s2) + 1)
    union = (e1 - s1 + 1) + (e2 - s2 + 1) - overlap
    if union != 0:
        return (overlap / union)
    else:
        return (0)


def recall(
    results: dict[str, list[MinimalSource]],
    ground_truth: dict[str, list[MinimalSource]],
    k: int,
    threshold: float = 0.05
) -> float:
    """Compute mean recall@k.

    Args:
        results: Retrieved sources per question ID.
        ground_truth: Correct sources per question ID.
        k: Number of results considered.
        threshold: Minimum IoU for a match.

    Returns:
        Recall between 0 and 1.
    """
    success = 0.0
    total_questions = 0

    for qid, gt_sources in ground_truth.items():
        if not gt_sources:
            continue

        total_questions += 1
        top = results.get(qid, [])[:k]
        found = 0

        for unit in gt_sources:
            if any(
                r.file_path == unit.file_path and
                iou(r, unit) >= threshold
                for r in top
            ):
                found += 1
        success += found / len(gt_sources)

    return success / total_questions if total_questions else 0.0
