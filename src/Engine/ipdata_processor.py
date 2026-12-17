#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   ipdata_processor.py                                  :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: jkrishna <jkrishna@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/13 10:43:25 by jkrishna            #+#    #+#            #
#   Updated: 2026/12/17 10:22:35 by jkrishna           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

import os

from tqdm import tqdm
from ..Base.model import (
    path_dict, ChunkNode, Tokenized_data, data as Data
)
from .md_text_chunking import md_txt_processor
from .python_chunking import python_processor
from .tokenizer import tokenization


def source_processor(
    data: Data,
    max_chunk_size: int
) -> list[Tokenized_data]:
    """Chunk and tokenize all source files.

    Args:
        data: Vocabulary to fill.
        max_chunk_size: Maximum characters per chunk.

    Returns:
        The tokenized chunks.

    Raises:
        ValueError: If the size is invalid or nothing is produced.
    """

    chunk_data_list: list[ChunkNode] = []
    source_files = []

    if not 100 <= max_chunk_size <= 2000:
        raise ValueError("max_chunk_size must be between 100 and 2000.")
    for dirpath, dirnames, filenames in os.walk(path_dict("DATA_PATH")):
        # ingest needed files
        for file in filenames:
            if file.endswith((".txt", ".md", ".py")):
                source_files.append(os.path.join(dirpath, file))

    if not source_files:
        raise ValueError("No supported source files found in data/raw/.")

    for file_path in tqdm(source_files, desc="Chunking"):
        if file_path.endswith((".txt", ".md")):
            md_txt_processor(
                chunk_data_list, file_path, max_chunk_size
            )

        elif file_path.endswith(".py"):
            python_processor(
                chunk_data_list, file_path, max_chunk_size
            )

    for obj in chunk_data_list:

        # if obj.file_path not in temp_list:
        #     temp_list.append(obj.file_path)

        if obj.char_count > max_chunk_size:
            print("########invalid_chunk######")
            print("File:", obj.file_path)
            print("Character count:", obj.char_count)
            print("Start:", obj.start_index)
            print("End:", obj.end_index)
            continue

    chunk_data_list = [
        c for c in chunk_data_list if c.char_count <= max_chunk_size
    ]
    if not chunk_data_list:
        raise ValueError("No chunks generated from source files.")

    tokenized_data = tokenization(data, chunk_data_list)
    if not tokenized_data:
        raise ValueError("Tokenization produces no data.")
    return tokenized_data
