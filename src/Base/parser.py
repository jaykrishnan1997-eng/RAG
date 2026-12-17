#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   parser.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: jkrishna <jkrishna@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/12 13:59:36 by jkrishna            #+#    #+#            #
#   Updated: 2026/12/17 10:04:54 by jkrishna           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

import os
import json

from .model import (
    UnansweredQuestion, RagDataset,
    MinimalSource, GivenAnswers, Question_stat
)


def json_loader(file_path: str) -> list[UnansweredQuestion]:
    """Load questions from a JSON file.

    Args:
        file_path: Path to the dataset file.

    Returns:
        The questions, or an empty list if the file is
        missing or not valid JSON.
    """
    try:
        with open(file_path, "r") as file:
            data = json.load(file)
    except FileNotFoundError:
        print(f"Error: {file_path} file was not found")
        return []
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON format in the file {file_path}")
        return []
    question_objects = []
    question_list = data["rag_questions"]

    for unit in question_list:
        object = UnansweredQuestion(
            question_id=unit["question_id"],
            question=unit["question"],
        )
        question_objects.append(object)
    return question_objects


def input_datatset_loader(
    file_path: str,
    q_stat: Question_stat
) -> RagDataset:
    """Load a dataset from a JSON file or directory.

    Args:
        file_path: JSON file or directory.
        q_stat: Receives the question count per file.

    Returns:
        The loaded dataset.

    Raises:
        Exception: If the path is neither of the two.
    """

    if file_path.endswith('.json'):
        question_objects = json_loader(file_path)
        q_stat.stat[file_path] = len(question_objects)
    elif os.path.isdir(file_path):
        question_objects = []
        res = []
        for root, dir_names, file_names in os.walk(file_path):
            for file in file_names:
                if file.endswith('.json'):
                    res.append(os.path.join(root, file))
        for file1 in res:
            temp_questions = json_loader(file1)
            question_objects.extend(temp_questions)
            q_stat.stat[file1] = len(temp_questions)
    else:
        raise Exception('Unsupportable files provided')

    return RagDataset(rag_questions=question_objects)

#  Given Answer loader


def ans_json_loader(file_path: str) -> list[GivenAnswers]:
    """Load answered questions; return [] if unreadable."""
    try:
        with open(file_path, "r") as file:
            data = json.load(file)
    except FileNotFoundError:
        print(f"Error: {file_path} file was not found")
        return []
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON format in the file {file_path}")
        return []
    answer_objects = []
    answer_list = data["rag_questions"]

    for unit in answer_list:
        sources_list = []
        for s in unit["sources"]:
            sources_list.append(MinimalSource(
                file_path=s["file_path"],
                first_character_index=s["first_character_index"],
                last_character_index=s["last_character_index"]
            ))
        object = GivenAnswers(
            question_id=unit["question_id"],
            question=unit["question"],
            answer=unit["answer"],
            sources=sources_list,
        )
        answer_objects.append(object)
    return answer_objects


def answer_loader(
    file_path: str,
    answer_stat: Question_stat
) -> RagDataset:
    """Load ground truth from a JSON file or a directory."""
    if file_path.endswith('.json'):
        answer_objects = ans_json_loader(file_path)
        answer_stat.stat[file_path] = len(answer_objects)
    elif os.path.isdir(file_path):
        answer_objects = []
        res = []
        for root, dir_names, file_names in os.walk(file_path):
            for file in file_names:
                if file.endswith('.json'):
                    res.append(os.path.join(root, file))
        for file1 in res:
            temp_answers = ans_json_loader(file1)
            answer_objects.extend(temp_answers)
            answer_stat.stat[file1] = len(temp_answers)
    else:
        raise Exception('Unsupportable files provided')

    return RagDataset(rag_questions=answer_objects)
