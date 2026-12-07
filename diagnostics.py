# from pathlib import Path

# files = [
#     ("data/raw/vllm-0.10.1/vllm/entrypoints/llm.py", 52100, 53776),
#     ("data/raw/vllm-0.10.1/docs/models/pooling_models.md", 3400, 5399),
# ]

# for path, start, end in files:
#     text = Path(path).read_text()
#     print(f"\n{'=' * 70}\n{path} [{start}:{end}]\n{'=' * 70}")
#     print(text[start:end])

from pathlib import Path

path = Path("data/raw/vllm-0.10.1/docs/models/pooling_models.md")
text = path.read_text(encoding="utf-8")

print(text[3400:5400])
