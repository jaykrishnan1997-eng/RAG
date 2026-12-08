
from src.Engine.md_text_chunking import md_txt_processor

file_path = "data/raw/vllm-0.10.1/RELEASE.md"
max_char = 2000

chunks = md_txt_processor([], file_path, max_char)

with open(file_path, "r", encoding="utf-8") as f:
    original = f.read()

print(f"Original length: {len(original)}")
print(f"Chunks generated: {len(chunks)}")

for i, chunk in enumerate(chunks):
    assert len(chunk.text) <= max_char
    assert chunk.text == original[
        chunk.start_index:chunk.end_index + 1
    ]
    assert isinstance(chunk.headings, list)
    assert isinstance(chunk.heading_levels, list)
    assert len(chunk.headings) == len(chunk.heading_levels)
    print(chunk.headings, chunk.heading_levels)

    print(
        f"Chunk {i + 1}: "
        f"{chunk.start_index}-{chunk.end_index}, "
        f"{len(chunk.text)} characters"
    )

print("All processor checks passed.")
