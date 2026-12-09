
# import json
# from src.Engine.recall import iou

# results_path = (
#     "data/output/search_results/UnansweredQuestions/"
#     "dataset_docs_public.json"
# )
# truth_path = (
#     "data/datasets/AnsweredQuestions/"
#     "dataset_docs_public.json"
# )

# with open(results_path, encoding="utf-8") as f:
#     results_data = json.load(f)

# with open(truth_path, encoding="utf-8") as f:
#     truth_data = json.load(f)

# question_text = (
#     "What method does vLLM's LLM class provide "
#     "for generating embedding vectors from prompts?"
# )

# question = next(
#     q for q in truth_data["rag_questions"]
#     if q["question"] == question_text
# )

# result = next(
#     q for q in results_data["search_results"]
#     if q["question_id"] == question["question_id"]
# )

# ground_truth = question["sources"][0]

# print("QUESTION:", question_text)
# print("\nEXPECTED SOURCE:")
# print(ground_truth)

# print("\nTOP 10 RETRIEVED CHUNKS:")

# for rank, source in enumerate(result["retrieved_sources"][:10], 1):
#     same_file = source["file_path"] == ground_truth["file_path"]

#     overlap = iou(
#         type("Source", (), source)(),
#         type("Source", (), ground_truth)(),
#     ) if same_file else 0.0

#     print(f"\nRank: {rank}")
#     print("File:", source["file_path"])
#     print(
#         "Offsets:",
#         source["first_character_index"],
#         source["last_character_index"],
#     )
#     print("Same file:", same_file)
#     print(f"IoU: {overlap:.4f}")

import json
from pathlib import Path

results_path = (
    "data/output/search_results/UnansweredQuestions/"
    "dataset_docs_public.json"
)
truth_path = (
    "data/datasets/AnsweredQuestions/"
    "dataset_docs_public.json"
)

with open(results_path, encoding="utf-8") as f:
    results_data = json.load(f)

with open(truth_path, encoding="utf-8") as f:
    truth_data = json.load(f)

question_text = (
    "What method does vLLM's LLM class provide "
    "for generating embedding vectors from prompts?"
)

question = next(
    q for q in truth_data["rag_questions"]
    if q["question"] == question_text
)

result = next(
    q for q in results_data["search_results"]
    if q["question_id"] == question["question_id"]
)


def show_source(source):
    path = Path(source["file_path"])

    with open(path, encoding="utf-8") as f:
        content = f.read()

    start = source["first_character_index"]
    end = source["last_character_index"] + 1

    print(f"\nFILE: {path}")
    print(f"OFFSETS: {start}:{end}")
    print("-" * 70)
    print(content[start:end])
    print("-" * 70)


print("EXPECTED GROUND-TRUTH PASSAGE")
show_source(question["sources"][0])

print("\nTOP-RANKED RETRIEVAL")
show_source(result["retrieved_sources"][0])
