#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   python_chunking.py                                   :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: jkrishna <jkrishna@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/15 09:34:07 by jkrishna            #+#    #+#            #
#   Updated: 2026/12/17 10:07:34 by jkrishna           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

import ast

from ..Base.model import ChunkNode, push
from .md_text_chunking import split


def get_node_offsets(
    node: ast.AST,
    content_lines: list[str],
) -> tuple[int, int]:
    """Find a node's position in the file.

    Args:
        node: AST node.
        content_lines: File lines with line endings.

    Returns:
        First and last character index.
    """

    deco = getattr(node, 'decorator_list', [])

    if deco:
        first_line: int = getattr(deco[0], 'lineno')
    else:
        first_line = getattr(node, 'lineno')

    end_line_number: int = getattr(node, 'end_lineno')
    col_offset: int = getattr(node, 'col_offset')
    end_col_offset: int = getattr(node, 'end_col_offset')

    start_line = content_lines[first_line - 1]
    end_line = content_lines[end_line_number - 1]

    start_index = (
        sum(len(line) for line in content_lines[:first_line - 1])
        + len(start_line.encode("utf-8")[:col_offset].decode("utf-8"))
    )

    end_index = (
        sum(len(line) for line in content_lines[:end_line_number - 1])
        + len(end_line.encode("utf-8")[:end_col_offset].decode("utf-8"))
        - 1
    )
    return start_index, end_index


def recursive_splitter(
    tree: ast.AST,
    temp_list: list[ChunkNode],
    file_path: str,
    max_char: int,
    content: str,
    content_lines: list[str],
) -> list[ChunkNode]:
    """Split AST nodes, recursing into oversized ones.

    Args:
        tree: AST to split.
        temp_list: List to append to.
        file_path: Source file.
        max_char: Maximum chunk size.
        content: Full file text.
        content_lines: File lines with line endings.

    Returns:
        The updated list.
    """

    node_list: list[ast.AST] = getattr(tree, 'body', [tree])

    for node in node_list:
        code_line = ast.get_source_segment(content, node) or ""

        if len(code_line) > max_char and hasattr(node, 'body'):
            node_body = getattr(node, 'body')
            # keep header as its own piece
            h_start, _ = get_node_offsets(node, content_lines)
            b_start, _ = get_node_offsets(node_body[0], content_lines)
            if b_start > h_start:
                temp_list.append(push(
                    content[h_start:b_start], file_path, h_start, b_start - 1
                ))

            for field in ('body', 'orelse', 'handlers', 'finalbody'):
                part = getattr(node, field, None)
                if not isinstance(part, list) or not part:
                    continue
                sub_tree = ast.Module(body=part, type_ignores=[])
                recursive_splitter(
                    sub_tree, temp_list, file_path,
                    max_char, content, content_lines)
        else:
            # Leaf node that's too long - emit as-it-is
            start_index, end_index = get_node_offsets(node, content_lines)
            original_segment = content[start_index:end_index + 1]

            temp_list.append(
                push(original_segment, file_path, start_index, end_index))
    return (temp_list)


def python_flush(
    temp_list: list[ChunkNode],
    merged_list: list[ChunkNode],
    content: str,
) -> list[ChunkNode]:
    """Join pending chunks into one.

    Args:
        temp_list: Chunks to join.
        merged_list: List to append to.
        content: Full file text.

    Returns:
        The updated merged list.
    """

    start = temp_list[0].start_index
    end = temp_list[-1].end_index
    merged_list.append(push(
        content[start: end + 1], temp_list[0].file_path, start, end
    ))
    return merged_list


def merger(
    chunk_list: list[ChunkNode],
    max_char: int,
    content: str,
) -> list[ChunkNode]:
    """Merge small chunks and split large ones.

    Args:
        chunk_list: Chunks in file order.
        max_char: Maximum chunk size.
        content: Full file text.

    Returns:
        The merged chunks.
    """

    merged_list: list[ChunkNode] = []
    temp_list: list[ChunkNode] = []

    for chunk in chunk_list:
        # single node too big, flush what we have, then split it
        if len(chunk.text) >= max_char:
            if temp_list:
                python_flush(temp_list, merged_list, content)
                temp_list = []
            split(merged_list, chunk.text, chunk.file_path, max_char,
                  chunk.start_index, chunk.end_index)
            continue

        # real span in the source if we add this node
        if temp_list:
            span = chunk.end_index - temp_list[0].start_index + 1
            if span >= max_char:
                python_flush(temp_list, merged_list, content)
                temp_list = []

        temp_list.append(chunk)

    if temp_list:
        python_flush(temp_list, merged_list, content)
    return merged_list


def python_processor(
    chunk_data_list: list[ChunkNode],
    file_path: str,
    max_char: int,
) -> list[ChunkNode]:
    """Given a python file, seperate them in heirarchy tree
    and then access it for chunking. Input: filepath, Output:
    list of first_character_index and last_character_index."""

    with open(file_path, 'r', encoding='utf-8') as file_object:
        content = file_object.read()

    content_lines = content.splitlines(keepends=True)

    if len(content) <= max_char:
        chunk_data_list.append(push(content, file_path, 0, len(content) - 1))
        return (chunk_data_list)

    # breakpoint()
    try:
        tree = ast.parse(content, type_comments=True)
    except SyntaxError as e:
        print(f"skipping {file_path}: {e}")
        return chunk_data_list

    try:
        broken_chunk_data_list = recursive_splitter(
            tree, [], file_path, max_char, content, content_lines)
    except Exception as e:
        print(f"Warning: skipping {file_path}: {e}")
        return chunk_data_list
    # print(broken_chunk_data_list)
    chunk_data_list.extend(
        merger(broken_chunk_data_list, max_char, content)
    )

    # for obj in chunk_data_list:
    #     print(f"[{obj.text}]: {obj.start_index},"
    #           f" {obj.end_index}, chunk_size = {obj.char_count} \n\n")
    return chunk_data_list
