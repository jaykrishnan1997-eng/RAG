import json
from src.Engine.recall import iou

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

results_by_id = {
    q["question_id"]: q["retrieved_sources"]
    for q in results_data["search_results"]
}

failures = []

for question in truth_data["rag_questions"]:
    ground_truth = question.get("sources", [])

    if not ground_truth:
        continue

    retrieved = results_by_id.get(question["question_id"], [])[:10]

    found = 0
    missed_sources = []

    for source in ground_truth:
        matched = any(
            r["file_path"] == source["file_path"]
            and iou(
                type("Source", (), r)(),
                type("Source", (), source)(),
            ) >= 0.05
            for r in retrieved
        )

        if matched:
            found += 1
        else:
            missed_sources.append(source)

    score = found / len(ground_truth)

    failures.append({
        "score": score,
        "question": question["question"],
        "found": found,
        "total": len(ground_truth),
        "missed": missed_sources,
    })

failures.sort(key=lambda x: x["score"])

print("\nWORST 15 QUESTIONS — Recall@10\n")

for item in failures[:15]:
    print("=" * 80)
    print(f"Recall: {item['score']:.2f} ({item['found']}/{item['total']})")
    print(f"Question: {item['question']}")
    print("Missed ground-truth sources:")

    for source in item["missed"]:
        print(
            f"  {source['file_path']} "
            f"[{source['first_character_index']}:"
            f"{source['last_character_index']}]"
        )

print("\nTotal evaluated:", len(failures))
