#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   model.py                                             :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: jkrishna <jkrishna@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/10 13:20:17 by jkrishna            #+#    #+#            #
#   Updated: 2026/12/17 10:04:25 by jkrishna           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

from __future__ import annotations
import uuid
from pydantic import BaseModel, Field
from typing import List
from collections.abc import Sequence


def path_dict(path_abbr: str) -> str:
    """Look up a default project path.

    Args:
        path_abbr: Short name of the path.

    Returns:
        The matching path.

    Raises:
        KeyError: If the name is unknown.
    """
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
    """A source file and its tokenized chunks."""
    def __init__(
        self,
        document: str,
        tokenized_data_nodes: list[Tokenized_data]
    ) -> None:
        """Store a file's chunks.

        Args:
            document: File path.
            tokenized_data_nodes: Tokenized chunks of the file.
        """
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
        """Store a chunk and its position.

        Args:
            text: Chunk text.
            file_path: Source file.
            char_count: Length of the text.
            start_index: First character index.
            end_index: Last character index.
        """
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
    """Create a chunk node.

    Args:
        code_line: Chunk text.
        file_path: Source file.
        start_index: First character index.
        end_index: Last character index.

    Returns:
        The new chunk node.
    """
    return ChunkNode(
            code_line,
            file_path,
            len(code_line),
            start_index,
            end_index,
    )


class MinimalSource(BaseModel):
    """A file path and character range pointing to a source."""
    file_path: str
    first_character_index: int
    last_character_index: int


class Tokenized_data:
    def __init__(
        self,
        token_list: list[int],
        node: ChunkNode,
    ) -> None:
        """Combine token IDs with a chunk.

        Args:
            token_list: Token IDs of the chunk.
            node: The chunk itself.
        """
        self.tokens = token_list
        self.text = node.text
        self.source = MinimalSource(
            file_path=node.file_path,
            first_character_index=node.start_index,
            last_character_index=node.end_index,
        )


class data:
    """Vocabulary and document storage."""
    def __init__(self) -> None:
        """Create an empty vocabulary and document list."""
        self.index_list: dict[str, int] = {" ": 0}
        self.current_index: int = 0
        self.documents: list[Document] = []

    def add_token(self, token: str) -> int:
        """Get a token's ID, adding the token if new.

        Args:
            token: Token to look up.

        Returns:
            The token's ID.
        """
        if token not in self.index_list:
            self.current_index += 1
            self.index_list[token] = self.current_index
        return self.index_list[token]

    def id_to_str(self, id: int) -> str:
        """Find the token for an ID.

        Args:
            id: Token ID.

        Returns:
            The token, or "Unknown_ID".
        """
        for key, value in self.index_list.items():
            if value == id:
                return key
        return "Unknown_ID"


class Question_stat:
    """Question counts per dataset file."""
    def __init__(self) -> None:
        """Create an empty count table."""
        self.stat: dict[str, int] = {}


class UnansweredQuestion(BaseModel):
    """A question with a unique ID."""
    question_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()))
    question: str


class GivenAnswers(BaseModel):
    """A ground-truth question loaded with answer and sources."""
    question_id: str
    question: str
    answer: str
    sources: List[MinimalSource]


class AnsweredQuestion(UnansweredQuestion):
    """A question with its answer and sources."""
    sources: List[MinimalSource]
    answer: str


class RagDataset(BaseModel):
    """A collection of RAG questions."""
    rag_questions: Sequence[
        AnsweredQuestion | UnansweredQuestion | GivenAnswers
    ]


class MinimalSearchResults(BaseModel):
    """The retrieved sources for one question."""
    question_id: str
    question: str
    retrieved_sources: List[MinimalSource]


class MinimalAnswer(MinimalSearchResults):
    """Search results plus the generated answer."""
    answer: str


class StudentSearchResults(BaseModel):
    """Search results for a whole dataset."""
    search_results: List[MinimalSearchResults]
    k: int


class StudentSearchResultsAndAnswer(BaseModel):
    """Search results and answers for a whole dataset."""
    search_results: List[MinimalAnswer]
    k: int
