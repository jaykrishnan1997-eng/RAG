
from pathlib import Path

path = Path("data/raw/vllm-0.10.1/docs/contributing/model/multimodal.md")
content = path.read_text(encoding="utf-8")

section = content[6389:20829]

for i, paragraph in enumerate(section.split("\n\n")):
    print(f"\n--- Paragraph {i} ({len(paragraph)} chars) ---")
    print(paragraph[:250])

# from pathlib import Path

# from src.Engine.md_text_chunking import build_sections


# MAX_CHAR = 2000
# DOCS_PATH = Path("data/raw/vllm-0.10.1/docs")

# total_files = 0
# total_sections = 0
# oversized_sections = []
# largest_section = None

# for path in DOCS_PATH.rglob("*.md"):
#     content = path.read_text(encoding="utf-8")
#     sections = build_sections(content)

#     total_files += 1
#     total_sections += len(sections)

#     for section in sections:
#         length = section["end"] - section["start"]

#         if largest_section is None or length > largest_section["length"]:
#             largest_section = {
#                 "file": str(path),
#                 "headings": section["headings"],
#                 "length": length,
#                 "start": section["start"],
#                 "end": section["end"],
#             }

#         if length > MAX_CHAR:
#             oversized_sections.append({
#                 "file": str(path),
#                 "headings": section["headings"],
#                 "length": length,
#                 "start": section["start"],
#                 "end": section["end"],
#             })


# print("\n=== CORPUS STATISTICS ===")
# print(f"Markdown files: {total_files}")
# print(f"Total sections: {total_sections}")
# print(f"Oversized sections: {len(oversized_sections)}")

# print("\n=== LARGEST SECTION ===")
# if largest_section:
#     for key, value in largest_section.items():
#         print(f"{key}: {value}")

# print("\n=== OVERSIZED SECTIONS ===")
# for section in oversized_sections:
#     print(
#         f"{section['file']} | "
#         f"{' > '.join(section['headings'])} | "
#         f"{section['length']} chars"
#     )
