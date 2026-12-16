#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   md_text_chunking.py                                  :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: jay-k <jay-k@student.42.fr>                  +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/08 13:43:37 by jkrishna            #+#    #+#            #
#   Updated: 2026/12/16 20:58:44 by jay-k              ###   ########.fr      #
#                                                                             #
# ########################################################################### #


from ..Base.model import ChunkNode, push


def split(
    chunk_data_list: list[ChunkNode],
    code_lines: str,
    file_path: str,
    max_char: int,
    start_index: int,
    actual_end_index: int
) -> list[ChunkNode]:
    """Given a big chunk inside the markdown files,
    this function breaks it into smaller chunks"""
    overlap: int = int(0.15 * max_char)
    # breakpoint()
    while code_lines != "":

        lines = code_lines[:max_char]
        end_index = start_index + len(lines) - 1

        chunk_data_list.append(
                    push(lines, file_path, start_index, end_index))
        if len(code_lines) <= max_char:
            break
        code_lines = code_lines[(max_char - overlap):]
        start_index += (max_char - overlap)
    return chunk_data_list


def md_txt_processor(
    chunk_data_list: list[ChunkNode],
    file_path: str,
    max_char: int,
) -> list[ChunkNode]:
    """Given a markdown file, seperate them in heirarchy tree
    and then access it for chunking. Input: filepath, Output:
    list of first_character_index and last_character_index."""
    code_lines: str = ""
    end: int
    start_index: int = 0
    end_index: int = 0
    seperator: str

    with open(file_path, 'r', encoding='utf-8') as file_object:

        content = file_object.read()
    buffer = content
    if file_path.endswith(".md"):
        seperator = "\n\n---\n\n"
    else:
        seperator = "\n\n"
    while buffer != "":
        if seperator in buffer:
            end = buffer.index(seperator) + len(seperator)
        else:
            end = len(buffer)
        code_lines = buffer[:end]
        end_index = start_index + end - 1
        if (end_index - start_index + 1) <= max_char:
            chunk_data_list.append(
                push(
                    code_lines, file_path,
                    start_index, end_index
                ))
        else:
            split(
                chunk_data_list, code_lines,
                file_path, max_char, start_index, end_index)
        start_index += end
        buffer = buffer[end:]

    # for obj in chunk_data_list:
    #     print(f"[{obj.text}]: {obj.start_index}, {obj.end_index} \n\n")

    return chunk_data_list
