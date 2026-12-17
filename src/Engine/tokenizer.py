#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   tokenizer.py                                         :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: jkrishna <jkrishna@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/28 10:46:58 by jkrishna            #+#    #+#            #
#   Updated: 2026/12/17 10:13:44 by jkrishna           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

from ..Base.model import (
    Tokenized_data,
    Document,
    ChunkNode,
    data as Data,
)
from tqdm import tqdm
import regex
import snowballstemmer

stemmer = snowballstemmer.stemmer("english")


def tokenize(data: Data, text: str) -> list[str]:
    """Split text into search tokens.

    Args:
        data: Vocabulary (unused).
        text: Text to split.

    Returns:
        The filtered tokens.
    """
    text = regex.sub(r"\bvLLM\b", "vllm", text, flags=regex.IGNORECASE)
    text = regex.sub(r"\bopenAI\b", "openai", text, flags=regex.IGNORECASE)
    # split camelCase / PascalCase, then lower case

    text = regex.sub(r"(?<=[a-z])(?=[A-Z])", " ", text)
    text = regex.sub(r"(?<=[A-Z]{2})(?=[A-Z][a-z])", " ", text)
    text = text.lower()

    word_list = []
    pattern1 = regex.compile(r"\p{L}+|\p{N}+(?:[.,]\p{N}+)*|[^\s]")
    word_list = pattern1.findall(text)

    # pattern2 = r'\p{L}+?(?:ing|ed|tion|ly|ment|ization)?|\p{N}+|[^\s]'
    divider = [
        "ing", "ed", "tion", "ly", "ment", "ization",
        "ness", "ity", "ism", "ist", "ance", "ence",
        "ure", "ary", "ory", "sion", "ation", "hood", "ship",
        "ous", "ful", "less", "able", "ible", "al",
        "ic", "ive", "ish", "en",
        "ify", "ize", "ise", "ate", "s"
        ]

    noice_words = [
        "a", "an", "the", "is", "are", "were", "was", "an", "be",
        "been", "and", "or", "but", "of", "at", "by", "from", "with"
    ]
    if word_list == [] and isinstance(text, str):
        if text not in noice_words:
            word_list.append(text)
        # word_list.append(text)
    result1 = []
    for word in word_list:
        for suffix in divider:

            if word.endswith(suffix):
                stem = word[:-len(suffix)]
                if len(stem) >= 3:
                    result1.append(stem)
                # prefix = word.split(suffix)[0]
                # if len(prefix) >= 3:
                #     result.append(prefix)
                #     result.append(suffix)
    STOP = set(noice_words) | {
        "what", "which", "when", "does", "do", "how", "in", "to", "for",
        "on", "it", "its", "as", "this", "that", "if", "when", "default",
        "value",
    }
    result1 = word_list + result1

    stems = [
        stemmer.stemWord(word)
        for word in word_list
        if word.isalpha()
    ]

    result2 = list(dict.fromkeys(word_list + stems))

    for i in result2:
        if i not in result1:
            result1.append(i)

    return [t for t in result1
            if t and t[0].isalnum() and t not in STOP
            and (len(t) > 1 or t.isdigit())]


def encode(data: Data, tokens: str | list[str]) -> int | list[int]:
    """Convert tokens to IDs.

    Args:
        data: Vocabulary, extended with new tokens.
        tokens: One token or a list.

    Returns:
        One ID or a list of IDs.
    """
    #  given a token or list of token find the corresponding index
    if isinstance(tokens, list):
        token_list = []
        for token in tokens:
            token_list.append(data.add_token(token))
        return token_list
    else:
        return data.add_token(tokens)


def decode(data: Data, ids: int | list[int]) -> str | list[str]:
    """Convert IDs to tokens.

    Args:
        data: Vocabulary, extended with new tokens.
        ids: One id or a list.

    Returns:
        One token or a list of tokens.
    """
    if isinstance(ids, list):
        return [data.id_to_str(id) for id in ids]
    else:
        return data.id_to_str(ids)


def tokenization(
    data: Data,
    chunk_node_list: list[ChunkNode]
) -> list[Tokenized_data]:
    """Tokenize and encode all chunks.

    Args:
        data: Vocabulary to fill.
        chunk_node_list: Chunks to process.

    Returns:
        The tokenized chunks.

    Raises:
        TypeError: If encoding does not return a list.
    """
    tokenized_data: list[Tokenized_data] = []

    for unit in tqdm(chunk_node_list, desc="Tokenizing"):
        tokens = tokenize(data, unit.text)
        encoded_tokens = encode(data, tokens)

        if isinstance(encoded_tokens, int):
            raise TypeError("Expected a list of token IDs")
        chunk = Tokenized_data(
            encoded_tokens,
            unit
        )

        tokenized_data.append(chunk)

    return tokenized_data
    # Must make it efficient by normailzation, but not for now.


def document_sort(
    document_names: list[str],
    tokenized_data_list: list[Tokenized_data]
) -> list[Document]:
    """Group chunks by file.

    Args:
        document_names: File paths.
        tokenized_data_list: All tokenized chunks.

    Returns:
        One document per file.
    """
    documents: list[Document] = []
    data_nodes: list[Tokenized_data] = []
    for doc_name in document_names:
        for item in tokenized_data_list:
            if item.source.file_path == doc_name:
                data_nodes.append(item)
        documents.append(Document(doc_name, data_nodes))
        data_nodes = []

    return documents
