#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   ipdata_processor.py                                  :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: jay-k <jay-k@student.42.fr>                  +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/13 10:43:25 by jkrishna            #+#    #+#            #
#   Updated: 2026/12/09 10:12:40 by jay-k              ###   ########.fr      #
#                                                                             #
# ########################################################################### #

import os

from tqdm import tqdm
from ..Base.model import path_dict, ChunkNode
# from .chunking import python_file_processor, md_txt_file_processor
from .md_text_chunking import md_txt_processor
from .python_chunking import python_processor
from .tokenizer import tokenization


def source_processor(data, max_chunk_size: int) -> None:
    """This is a inital point that divides the task,
     we do through every single file in raw folder
     and this is where the branching happens (like txt or py etc)"""
    # source_location: dict[str, List[int, int]] = {}
    chunk_data_list: list[ChunkNode] = []
    processed_files: list[str] = []
    temp_list = []
    source_files = []

    for dirpath, dirnames, filenames in os.walk(path_dict("DATA_PATH")):
        # ingest needed files
        for file in filenames:
            if file.endswith((".txt", ".md", ".py")):
                source_files.append(os.path.join(dirpath, file))

    for file_path in tqdm(source_files, desc="Chunking"):
        if file_path.endswith((".txt", ".md")):
            md_txt_processor(
                chunk_data_list, file_path, max_chunk_size
            )

        elif file_path.endswith(".py"):
            python_processor(
                chunk_data_list, file_path, max_chunk_size
            )

        processed_files.append(file_path)

    data.documents = processed_files

    for obj in chunk_data_list:

        if obj.file_path not in temp_list:
            temp_list.append(obj.file_path)

        if obj.char_count > max_chunk_size:
            print("########invalid_chunk######")
            print("File:", obj.file_path)
            print("Character count:", obj.char_count)
            print("Start:", obj.start_index)
            print("End:", obj.end_index)
            continue

    # missing_files = set(processed_files) - set(temp_list)
    # print("files without chunks:", len(missing_files))

    chunk_data_list = [
        c for c in chunk_data_list if c.char_count <= max_chunk_size
    ]
    # for file in sorted(missing_files):
    #     print(file)
    # with open("filenames.txt", "w") as fn:

    #     for name in processed_files:
    #         fn.write(name + "\n")
    # print(f" length of processed files: {len(temp_list)}")
    # print(f" length of total files: {len(processed_files)}")
    # for file in processed_files:
    #     if file not in temp_list:
    #         print(file)
    return tokenization(data, chunk_data_list)
