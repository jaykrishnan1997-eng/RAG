#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   md_text_chunking.py                                  :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: jkrishna <jkrishna@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/17 10:11:42 by jkrishna            #+#    #+#            #
#   Updated: 2026/12/08 13:39:23 by jkrishna           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

import re
from ..Base.model import ChunkNode, push


def build_sections(content: str):
    """Split Markdown into sections while retaining parent headings."""
    pattern = re.compile(
        r"^(#{1,6})[ \t]+(.+?)\s*$",
        re.MULTILINE
    )

    matches = list(pattern.finditer(content))
    sections = []
    heading_stack = []

    # if no heading, preserve entire file
    if not matches:
        if content:
            sections.append({
                "start": 0,
                "end": len(content),
                "headings": [],
                "heading_levels": [],
                "text": content,
            })
        return sections

    # Preserve content before the first heading.
    if matches[0].start() > 0:
        preamble_end = matches[0].start()

        sections.append({
            "start": 0,
            "end": preamble_end,
            "headings": [],
            "heading_levels": [],
            "text": content[:preamble_end],
        })

    for i, match in enumerate(matches):
        level = len(match.group(1))
        title = match.group(2)

        heading_stack = [
            item for item in heading_stack
            if item[0] < level
        ]
        heading_stack.append((level, title))

        start = match.start()
        end = (
            matches[i + 1].start()
            if i + 1 < len(matches)
            else len(content)
        )

        # context = " > ".join(item[1] for item in heading_stack)
        # indexed_text = f"{context}\n\n{content[start:end]}"

        sections.append({
            "start": start,
            "end": end,
            "headings": [item[1] for item in heading_stack],
            "heading_levels": [item[0] for item in heading_stack],
            "text": content[start:end],
        })

    # return sections
    merged_sections = []

    for section in sections:
        if (
            merged_sections
            and section["text"].strip().startswith("#")
            and len(section["text"].strip().splitlines()) == 1
        ):
            previous = merged_sections[-1]
            previous["text"] += section["text"]
            previous["end"] = section["end"]
            continue

        merged_sections.append(section)

    return merged_sections


def split(
    chunk_data_list, code_lines,
    file_path, max_char,
    start_index, actual_end_index,
    headings=None, heading_levels=None,
):
    """Given a big chunk inside the markdown files,
    this function breaks it into smaller chunks"""
    overlap: int = int(0.15 * max_char)
    # breakpoint()
    while code_lines != "":

        lines = code_lines[:max_char]
        end_index = start_index + len(lines) - 1

        chunk_data_list.append(
                    push(
                        lines, file_path, start_index,
                        end_index, headings, heading_levels))
        if len(code_lines) <= max_char:
            break
        code_lines = code_lines[(max_char - overlap):]
        start_index += (max_char - overlap)
    return chunk_data_list


def md_txt_processor(
    chunk_data_list,
    file_path: str,
    max_char: int,
) -> list[ChunkNode]:
    """Given a markdown file, seperate them in heirarchy tree
    and then access it for chunking. Input: filepath, Output:
    list of first_character_index and last_character_index."""

    if max_char <= 0:
        raise ValueError("max_char must be greater than zero")

    with open(file_path, 'r', encoding='utf-8') as file_object:
        content = file_object.read()

    sections = build_sections(content)
    for section in sections:
        code_lines = section["text"]
        headings = section["headings"]
        heading_levels = section["heading_levels"]
        start_index = section["start"]
        end_index = section["end"] - 1

        if len(code_lines) <= max_char:
            chunk_data_list.append(
                push(
                    code_lines, file_path,
                    start_index, end_index,
                    headings, heading_levels
                ))
        else:
            split(
                chunk_data_list, code_lines,
                file_path, max_char, start_index, end_index,
                headings, heading_levels)

    # for obj in chunk_data_list:
    #     print(f"[{obj.text}]: {obj.start_index}, {obj.end_index} \n\n")

    return chunk_data_list
