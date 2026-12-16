#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   model.py                                             :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: jay-k <jay-k@student.42.fr>                  +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/10 13:20:17 by jkrishna            #+#    #+#            #
#   Updated: 2026/12/16 20:40:02 by jay-k              ###   ########.fr      #
#                                                                             #
# ########################################################################### #

from __future__ import annotations
import uuid
from pydantic import BaseModel, Field
from typing import List
from collections.abc import Sequence


def path_dict(path_abbr: str) -> str:
    """A dictionary to store all the file paths like: un answered questions,
    answered questions, output location etc"""
    path = {
        "DATA_PATH": "data/raw/vllm-0.10.1",


        "ip_unans_path":
        "data/datasets/UnansweredQuestions",
        "ip_unans_code_path":
        "data/datasets/UnansweredQuestions/dataset_code_public.json",
        "ip_unans_docs_path":
        "data/datasets/UnansweredQuestions/dataset_docs_public.json",

        "ip_ans_path":
        "data/datasets/AnsweredQuestions",
        "ip_ans_code_path":
        "data/datasets/AnsweredQuestions/dataset_code_public.json",
        "ip_ans_docs_path":
        "data/datasets/AnsweredQuestions/dataset_docs_public.json",

        "STUDENT_SEARCH_RESULTS_PATH":
        ("data/output/search_results/UnansweredQuestions"
            "/dataset_docs_public.json"),
        "OUTPUT_PATH": "data/output/search_results/UnansweredQuestions",
        "VECTOR_PATH": "data/vector"
    }
    return path[path_abbr]


class Document:
    def __init__(
        self,
        document: str,
        tokenized_data_nodes: list[Tokenized_data]
    ) -> None:
        """Store document name and tokenized data nodes"""
        self.name: str = document
        self.data_nodes: list[Tokenized_data] = tokenized_data_nodes


class ChunkNode:
    def __init__(
        self,
        text: str,
        file_path: str,
        char_count: int,
        start_index: int,
        end_index: int,
    ) -> None:
        """Chunk node stores the chunk in string format, filepath,
        number of characters, starting and ending index."""
        self.text: str = text
        self.file_path: str = file_path
        self.char_count: int = char_count
        self.start_index: int = start_index
        self.end_index: int = end_index


def push(
    code_line: str,
    file_path: str,
    start_index: int,
    end_index: int,
) -> ChunkNode:
    """This function creates a chunk node with the provided data
    of codeline, file path, starting and ending index."""
    return ChunkNode(
            code_line,
            file_path,
            len(code_line),
            start_index,
            end_index,
    )


class MinimalSource(BaseModel):

    file_path: str
    first_character_index: int
    last_character_index: int


class Tokenized_data:
    def __init__(
        self,
        token_list: list[int],
        node: ChunkNode,
    ) -> None:
        """For making a tokenized data object: with tokens, the text
        itself and the minimal source(file path, first and last
        character index)"""
        self.tokens = token_list
        self.text = node.text
        self.source = MinimalSource(
            file_path=node.file_path,
            first_character_index=node.start_index,
            last_character_index=node.end_index,
        )


class data:
    def __init__(self) -> None:
        self.index_list: dict[str, int] = {" ": 0}
        self.current_index: int = 0
        self.documents: list[Document] = []

    def add_token(self, token: str) -> int:
        if token not in self.index_list:
            self.current_index += 1
            self.index_list[token] = self.current_index
        return self.index_list[token]

    def id_to_str(self, id: int) -> str:
        for key, value in self.index_list.items():
            if value == id:
                return key
        return "Unknown_ID"


class Question_stat:
    def __init__(self) -> None:
        self.stat: dict[str, int] = {}


class UnansweredQuestion(BaseModel):
    question_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()))
    question: str


class GivenAnswers(BaseModel):
    question_id: str
    question: str
    answer: str
    sources: List[MinimalSource]


class AnsweredQuestion(UnansweredQuestion):
    sources: List[MinimalSource]
    answer: str


class RagDataset(BaseModel):
    rag_questions: Sequence[
        AnsweredQuestion | UnansweredQuestion | GivenAnswers
    ]


class MinimalSearchResults(BaseModel):
    question_id: str
    question: str
    retrieved_sources: List[MinimalSource]


class MinimalAnswer(MinimalSearchResults):
    answer: str


class StudentSearchResults(BaseModel):
    search_results: List[MinimalSearchResults]
    k: int


class StudentSearchResultsAndAnswer(BaseModel):
    search_results: List[MinimalAnswer]
    k: int
