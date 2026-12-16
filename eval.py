# #!/usr/bin/env python3

# import pickle

# from src.Base.model import data, UnansweredQuestion
# from src.Engine.retrieval import BM25_retrieval


# EVALUATION_CASES = [
#     {
#         "question": "How do I start the vLLM API server?",
#         "expected": "docs/serving/openai_compatible_server.md",
#     },
#     {
#         "question": "How do I configure speculative decoding?",
#         "expected": "docs/features/spec_decode.md",
#     },
#     {
#         "question": "How do I configure structured outputs?",
#         "expected": "docs/features/structured_outputs.md",
#     },
#     {
#         "question": "How do I use tool calling?",
#         "expected": "docs/features/tool_calling.md",
#     },
#     {
#         "question": "How do I configure the vLLM serve command?",
#         "expected": "docs/configuration/serve_args.md",
#     },
#     {
#         "question": "How do I start the OpenAI-compatible API server?",
#     },
#     {
#         "question": "How do I configure vLLM serve arguments?",
#     },
# ]




# def load_index():
#     data_store = data()

#     with open("data/processed/index.pkl", "rb") as f:
#         saved = pickle.load(f)

#     data_store.index_list = saved["index_list"]
#     data_store.current_index = saved["current_index"]

#     return data_store, saved["documents"]


# def retrieve_cases(data_store, documents, k=10):
#     questions = [
#         UnansweredQuestion(question=case["question"])
#         for case in EVALUATION_CASES
#     ]

#     bm25 = BM25_retrieval(data_store, documents, questions)

#     return bm25.query_score


# def hit_at_k(results, expected, k):
#     top_results = results[:k]

#     return any(
#         expected in node.source.file_path
#         for _, node in top_results
#     )


# def reciprocal_rank(results, expected):
#     for rank, (_, node) in enumerate(results, start=1):
#         if expected in node.source.file_path:
#             return 1 / rank

#     return 0.0


# def evaluate():
#     data_store, documents = load_index()

#     results = retrieve_cases(data_store, documents)

#     hit_scores = {k: [] for k in (1, 3, 5, 10)}
#     reciprocal_scores = []

#     print("\n========== RETRIEVAL EVALUATION ==========\n")

#     for case, ranked_results in zip(EVALUATION_CASES, results):
#         question = case["question"]
#         expected = case["expected"]

#         rr = reciprocal_rank(ranked_results, expected)
#         reciprocal_scores.append(rr)

#         print(f"Question: {question}")
#         print(f"Expected: {expected}")

#         for k in hit_scores:
#             hit = hit_at_k(ranked_results, expected, k)
#             hit_scores[k].append(int(hit))
#             print(f"Hit@{k}: {hit}")

#         print(f"Reciprocal Rank: {rr:.4f}")

#         if ranked_results:
#             best_score, best_node = ranked_results[0]
#             print(
#                 f"Top result: {best_node.source.file_path} "
#                 f"(score: {best_score:.4f})"
#             )
#         else:
#             print("Top result: No results")

#         print("-" * 60)
#         print("\nTop 15 retrieved chunks:")

#         for rank, (score, node) in enumerate(ranked_results[:15], 1):
#             print(
#                 f"{rank:2}. {score:.4f} "
#                 f"{node.source.file_path}"
#             )
#     print("\n========== SUMMARY ==========\n")

#     for k, scores in hit_scores.items():
#         average = sum(scores) / len(scores) if scores else 0
#         print(f"Hit@{k}: {average:.3f}")

#     mrr = (
#         sum(reciprocal_scores) / len(reciprocal_scores)
#         if reciprocal_scores else 0
#     )

#     print(f"MRR: {mrr:.3f}")


# if __name__ == "__main__":
#     evaluate()
import snowballstemmer

stemmer = snowballstemmer.stemmer("english")

words = [
    "configure",
    "configuration",
    "configured",
    "configuring",
    "config",
    "compatible",
    "compatibility",
]

for word in words:
    print(word, "->", stemmer.stemWord(word))