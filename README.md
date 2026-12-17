*This project has been created as part of the 42 curriculum by jkrishna.*
 
# RAG against the machine
 
## Description
 
A Retrieval-Augmented Generation (RAG) system that answers questions about the
vLLM 0.10.1 codebase. It indexes the repository, retrieves the most relevant
snippets for a question with a hand-written BM25 implementation, and gives
them to a small local model (`Qwen/Qwen3-0.6B`) that writes an answer grounded
in those snippets. Retrieval quality is measured with recall@k.
 
**Goal:** a model only knows what it was trained on. Instead of retraining it,
we let it look up the right pages of a "manual" (the vLLM repository) at answer
time.
 
**Overview of the features**
- Two chunking strategies: Python AST-based chunking and separator-based
  Markdown/text chunking, with a maximum chunk size of 2,000 characters.
- BM25 retrieval implemented from scratch (no retrieval library).
- Custom tokenizer with camelCase/PascalCase splitting, stop-word filtering,
  and Snowball English stemming.
- Persistent index under `data/processed/`.
- Fire CLI: `index`, `search`, `search_dataset`, `answer`, `answer_dataset`,
  `evaluate`.
- Pydantic models for the structures exchanged between stages.
- `tqdm` progress bars for long operations.
 
## Instructions
 
**Requirements:** Python 3.10 to 3.12, [uv](https://docs.astral.sh/uv/).
 
Free disk space: allow about 2 GB for the environment (including CPU-only
PyTorch) and about 1.5 GB for the model weights, downloaded on the first
`answer` or `answer_dataset` run. Actual requirements depend on the machine
and existing caches.
 
```bash
make install                      # or: uv sync
uv run --active python -m src index --max_chunk_size 2000
```
 
The project layout expected by the evaluation:
 
```text
src/                              Python module
data/raw/vllm-0.10.1/             indexed sources
data/processed/                   index written by `index`
data/datasets/UnansweredQuestions/ and AnsweredQuestions/
data/output/search_results/<DatasetScope>/
data/output/search_results_and_answer/<DatasetScope>/
```
 
**Makefile rules:** `install`, `run` (`make run ARGS='<command> ...'`, default
`index`), `debug`, `clean`, `fclean`, `lint`, `lint-strict`.
 
**Disk-space notes**
- Hugging Face cache location is configured in `src/__main__.py`. If
  `/goinfre` exists, the code defaults to `/goinfre/$USER/hf-cache`; otherwise
  it defaults to `~/.cache/huggingface`. `HF_HOME` can be set explicitly to
  override this.
- The Makefile detects `/goinfre` and moves the virtual environment and caches
  there automatically when you use `make`.
- After `source /goinfre/$USER/ram-venv/bin/activate`, the `--active` flag
  makes `uv run` use that environment.
 
### Example usage
 
```bash
# 1. Index the corpus (once, and again after any chunker/tokenizer change)
uv run --active python -m src index --max_chunk_size 2000
 
# 2. Single query
uv run --active python -m src search "How to configure OpenAI server?" --k 10
uv run --active python -m src answer "How to configure OpenAI server?" --k 5
 
# 3. Docs dataset: search, evaluate, answer
uv run --active python -m src search_dataset \
  --dataset_path data/datasets/UnansweredQuestions/dataset_docs_public.json \
  --k 10 \
  --save_directory data/output/search_results/UnansweredQuestions
 
uv run --active python -m src evaluate \
  data/output/search_results/UnansweredQuestions/dataset_docs_public.json \
  data/datasets/AnsweredQuestions/dataset_docs_public.json
 
uv run --active python -m src answer_dataset \
  --student_search_results_path data/output/search_results/UnansweredQuestions/dataset_docs_public.json \
  --save_directory data/output/search_results_and_answer/UnansweredQuestions
 
# 4. Code dataset: search, evaluate, answer
uv run --active python -m src search_dataset \
  --dataset_path data/datasets/UnansweredQuestions/dataset_code_public.json \
  --k 10 \
  --save_directory data/output/search_results/UnansweredQuestions
 
uv run --active python -m src evaluate \
  data/output/search_results/UnansweredQuestions/dataset_code_public.json \
  data/datasets/AnsweredQuestions/dataset_code_public.json
 
uv run --active python -m src answer_dataset \
  --student_search_results_path data/output/search_results/UnansweredQuestions/dataset_code_public.json \
  --save_directory data/output/search_results_and_answer/UnansweredQuestions
```
 
### Scoring with the moulinette
 
The official grader is not part of this repository. Unzip `moulinette.zip`,
rename the binary for your system to `moulinette`, place it in the repository
root and run `chmod +x moulinette`. After `index` and `search_dataset`:
 
```bash
# docs
./moulinette evaluate_student_search_results \
  data/output/search_results/UnansweredQuestions/dataset_docs_public.json \
  data/datasets/AnsweredQuestions/dataset_docs_public.json \
  --k 10 --max_context_length 2000
# code
./moulinette evaluate_student_search_results \
  data/output/search_results/UnansweredQuestions/dataset_code_public.json \
  data/datasets/AnsweredQuestions/dataset_code_public.json \
  --k 10 --max_context_length 2000
```
 
Required Recall@5: 80% for docs, 50% for code.
 
Edge cases (empty query, `k=0`, missing file, malformed JSON, and queries
with no matching results) are handled with a one-line error or "No results
found" rather than an unhandled traceback.
 
## System architecture
 
```text
Corpus (data/raw)
   |  os.walk, .py / .md / .txt
   v
Chunking  (Python: AST split-then-merge | Markdown/text: separator split)
   |  chunks <= 2000 characters, each with file_path + character range
   v
Tokenizer --> vocabulary (token -> id) --> BM25 statistics
   |  chunks + vocabulary saved to data/processed/; statistics
   |  are recomputed at search time
   v
Retrieve top-k chunks  --> StudentSearchResults JSON
   |
   v
Augment: use retrieved text/ranges to build the context
   |
   v
Generate: Qwen3-0.6B (chat template, greedy decoding)
   --> StudentSearchResultsAndAnswer JSON
```
 
Two commands are intentionally separate. `search_dataset` writes the search
results file, the evaluation command scores that file, and `answer_dataset`
reads it. The answers are therefore generated from the sources saved in the
search-results file.
 
| Module | Role |
|---|---|
| `src/__main__.py` | Fire CLI, indexing/search commands, and generation helper |
| `src/Base/model.py` | Pydantic models and shared data structures |
| `src/Base/parser.py` | Dataset loaders |
| `src/Engine/python_chunking.py` | AST-based Python chunker |
| `src/Engine/md_text_chunking.py` | Markdown/text chunker |
| `src/Engine/tokenizer.py` | Tokenization, stemming, vocabulary encoding, and document grouping |
| `src/Engine/retrieval.py` | BM25 statistics and ranking |
| `src/Engine/recall.py` | IoU and recall@k |
 
## Chunking strategy
 
Chunk size is set by `--max_chunk_size` (default 2,000 characters). The
chunkers are designed to keep chunks within this limit because the evaluation
expects source ranges no longer than the configured maximum.
 
**Python files: AST split-then-merge.**
1. Parse the file with `ast`. Use the AST to find node boundaries; chunk text
   comes from the original source so character offsets remain tied to the
   original file.
2. A node that fits is kept whole. An oversized function, class, `if`, or
   `try` structure is split recursively. Headers and decorators are handled
   separately, followed by body-related nodes in source order.
3. Neighbouring small pieces are merged while the resulting source span stays
   below the maximum size.
4. A single leaf that is still too long falls back to fixed-size splitting.
 
**Markdown and text files.** Markdown is split at horizontal rules (`---`
surrounded by blank lines), and plain-text files are split at blank lines. A
piece longer than the maximum chunk size is cut into fixed-size windows with
15% overlap, so text near a cut also appears in the next chunk. Headings are
not used as split points.
 
**Effect of chunk size.** Too small: an answer can be split across chunks, the
context loses its surroundings, and the index gets larger. Too large: one
chunk can mix several topics, BM25 scores can be diluted, and overlap with a
small reference range (IoU >= 0.05) can be affected. The 2,000-character
default is the configured maximum used for the current results.
 
## Retrieval method
 
**BM25, written by hand.**
 
```text
score(q, d) = sum over query terms t of
    IDF(t) * tf(t, d) * (k1 + 1) /
    (tf(t, d) + k1 * (1 - b + b * |d| / avgdl))
 
IDF(t) = ln(1 + (N - n_t + 0.5) / (n_t + 0.5))
```
 
- A "document" for BM25 statistics is one chunk (not one source file).
- Current parameters: `k1 = 1.2`, `b = 0.4`.
- The query is tokenized with the same function as the chunks, and duplicate
  query tokens are removed so a repeated word is not counted twice.
- Chunks are ranked by score and the top `k` are returned.
- Term frequency and document frequency statistics are computed over chunks.
 
**BM25 vs TF-IDF.** TF-IDF grows linearly with term frequency and does not
include BM25's chunk-length normalization. BM25 saturates term frequency
(`k1`) and normalizes by chunk length (`b`), so repeating a term many times
does not increase its contribution without limit.
 
**Tokenizer (what the index keeps).** Questions can paraphrase concepts or
quote identifiers, so the tokenizer aims to make related forms match:
- Known names such as `vLLM` and `OpenAI` are normalized consistently.
- camelCase and PascalCase boundaries are split before lowercasing.
- Words are lowercased and tokenized using a Unicode-aware regular expression.
- Common stop words, punctuation-only tokens, and most one-character tokens
  are filtered.
- A small hand-written suffix list also adds shortened forms of words.
- Snowball's English stemmer is applied to alphabetic tokens. Original tokens
  and their stems are retained, with duplicates removed.
- The same tokenization path is used for indexed text and search queries.
 
## Performance analysis
 
The following are the latest results from the project's own `evaluate`
command, using the current saved index and the public datasets. Recall is
calculated using the project's IoU-based matching rule (IoU >= 0.05).
 
| Dataset | Recall@1 | Recall@3 | Recall@5 | Recall@10 |
|---|---:|---:|---:|---:|
| Docs (`dataset_docs_public.json`, 100 questions) | 0.600 | 0.780 | **0.810** | 0.870 |
| Code (`dataset_code_public.json`) | 0.364 | 0.576 | **0.626** | 0.667 |
 
These are results from the local `evaluate` command; they should not be
described as official moulinette scores unless independently confirmed against
the moulinette output. Results can change when the tokenizer, chunker, BM25
parameters, corpus, or evaluation data changes.
 
The latest indexing run processed 1,969 source documents and produced 13,040
chunks. On the 42 campus machine, the observed indexing run took approximately
one minute. Runtime varies with machine load, cache state, and storage speed.
 
## Answer generation
 
- Model: `Qwen/Qwen3-0.6B`, run locally.
- Prompt built with the model's chat template; thinking mode disabled
  (`enable_thinking=False`); greedy decoding; at most 250 new tokens.
- The single-query `answer` command takes the top `k` BM25 chunks and builds a
  context labelled `[Source i: path]`.
- The current implementation truncates the assembled context to 4,000
  characters before generation. This is a character limit, not a tokenizer-
  measured token limit.
- `answer_dataset` re-reads each retrieved source range from its source file
  and constructs the context from those ranges. It also applies the 4,000-
  character context limit.
- The system prompt instructs the model to answer only from the provided
  context and to use a fixed refusal sentence when the context does not
  contain the answer.
- A post-generation grounding check compares words in the answer with words
  in the context. If fewer than half of the checked answer words occur in the
  context, the answer is replaced with the refusal. This is a lightweight
  lexical check, not a guarantee of factual correctness.
 
## Design decisions
 
- **BM25 only, no embeddings.** The project uses a lexical retrieval method.
  Identifiers in code can be matched directly, and the index can be built
  locally without an embedding model.
- **Own BM25 and tokenizer.** No retrieval library is used, so the scoring,
  tokenization, stemming, and parameters can be inspected and tuned.
- **AST for Python structure, source text for chunks.** This keeps character
  offsets tied to the original source, which is what the recall metric
  compares.
- **Simple Markdown chunking.** Splitting on separators, with overlapping
  windows for long pieces, is easy to follow and keeps exact character
  offsets. The trade-off is that a chunk can start or end mid-section.
- **Persisted index (pickle).** `search` loads the saved index instead of
  re-chunking the corpus for every query.
- **Search and answer as separate commands.** They exchange a JSON file, so
  retrieval results can be evaluated independently from generated answers.
- **Grounding check plus refusal.** A BM25 score threshold alone is not used
  to decide whether a query is answerable. The prompt and post-generation
  lexical check provide a basic refusal mechanism.
- **float32 on CPU.** The current model-loading code requests float32, avoiding
  unsupported or slow low-precision execution on some CPUs.
- **CPU-only torch** (`pyproject.toml`), to avoid installing large CUDA wheels.
 
## Challenges faced
 
- **Offsets that did not match the text.** Merged chunks must be built from
  source slices so their text and `first/last_character_index` refer to the
  same original range. The implementation was adjusted to preserve exact
  source offsets and handle split Python structures.
- **Questions vs code vocabulary.** Identifiers such as `trust_remote_code`
  or `BatchedExperts` do not look like ordinary question words. Tokenization,
  case-boundary splitting, and stemming help bridge some of that gap.
- **A dataset label that did not point at the answer.** A reference range can
  be in a different part of a file than expected. Check labels before tuning
  retrieval for an individual example.
- **BM25 performance.** Computing chunk statistics once and reusing them
  avoids recalculating the same statistics for every query.
- **Small model limitations.** A small local model can produce incomplete or
  unsupported answers. The strict prompt and grounding check are safeguards,
  not a substitute for answer-quality evaluation.
- **Disk space and memory.** A small home quota can break model downloads, and
  other processes can make CPU generation slower. The cache location can be
  moved, CPU-only PyTorch reduces installation size, and closing memory-heavy
  applications can help.
 
## Resources
 
### 1. Understanding RAG
 
- **Lewis et al., "Retrieval-Augmented Generation for Knowledge-Intensive NLP
  Tasks"** (https://arxiv.org/pdf/2005.11401): the original paper. It
  introduced the idea of combining a model's own knowledge with an external
  source.
- **IBM, "What is retrieval-augmented generation"**
  (https://www.ibm.com/think/topics/retrieval-augmented-generation) and
  **Fraunhofer IESE, RAG blog**
  (https://www.iese.fraunhofer.de/blog/retrieval-augmented-generation-rag/):
  explanations of indexing, retrieving, augmenting, and generating.
- **Parametric vs non-parametric memory**
  (https://lawrence-emenike.medium.com/a-straightforward-explanation-of-parametric-vs-non-parametric-memory-in-llms-f0b00ac64167):
  knowledge stored in model weights compared with knowledge fetched at
  answer time.
- **IBM, "RAG vs fine-tuning"**
  (https://www.ibm.com/think/topics/rag-vs-fine-tuning) and **"Fine-tuning
  RAG"** (https://arxiv.org/pdf/2505.10792): when to retrieve and when to
  retrain.
- **Learn RAG From Scratch, LangChain tutorial**
  (https://www.youtube.com/watch?v=sVcwVQRHIc8) and the
  **rag-from-scratch repository**
  (https://github.com/langchain-ai/rag-from-scratch): a walkthrough of the
  RAG pipeline.
- **RAG series by j13mehul**
  (https://medium.com/@j13mehul/rag-part-1-from-naive-to-advanced-cb40674a7738):
  background on naive vs advanced RAG and indexing.
- **Springer, "Retrieval-Augmented Generation (RAG)"**
  (https://link.springer.com/article/10.1007/s12599-025-00945-3) and
  **Red Hat, "What is vLLM"**
  (https://www.redhat.com/en/topics/ai/what-is-vllm): background on RAG and
  the codebase being indexed.
 
### 2. Chunking
 
- **Jillani Soft Tech, "Optimizing chunking strategies for RAG with Python"**
  (https://jillanisofttech.medium.com/optimizing-chunking-strategies-for-retrieval-augmented-generation-rag-applications-with-python-c3ab5060d3e4):
  starting point for comparing fixed-size, recursive, and structure-aware
  chunking.
- **Weaviate, "Chunking strategies for RAG"**
  (https://weaviate.io/blog/chunking-strategies-for-rag) and **Databricks,
  "The ultimate guide to chunking strategies"**
  (https://community.databricks.com/t5/technical-blog/the-ultimate-guide-to-chunking-strategies-for-rag-applications/ba-p/113089):
  trade-offs between chunk size and overlap.
- **"What is chunk size and chunk overlap"**
  (https://dev.to/tak089/what-is-chunk-size-and-chunk-overlap-1hlj): background
  on chunk size and overlap.
- **LangChain, RecursiveCharacterTextSplitter**
  (https://docs.langchain.com/oss/python/integrations/splitters/recursive_text_splitter)
  and **"Recursive chunking in RAG"**
  (https://oneuptime.com/blog/post/2026-01-30-rag-recursive-chunking/view):
  ideas behind hierarchical splitting and split-then-merge.
- **Supermemory, "Building code-chunk: AST-aware code chunking"**
  (https://supermemory.ai/blog/building-code-chunk-ast-aware-code-chunking/):
  inspiration for syntax-aware Python chunking.
- **GeeksforGeeks, "Splitting and merging chunks"**
  (https://www.geeksforgeeks.org/nlp/nlp-splitting-and-merging-chunks/):
  background on merging neighbouring small pieces.
- **Python `ast` documentation**
  (https://docs.python.org/3/library/ast.html), **Green Tree Snakes**
  (https://greentreesnakes.readthedocs.io/), and **Earthly, "Python AST"**
  (https://earthly.dev/blog/python-ast/): Python AST node types and attributes.
- **Markdown chunkers** (https://github.com/ghostfix-pm/rag-chunker,
  https://pypi.org/project/markdown-chunker/) and **Microsoft MarkItDown**
  (https://github.com/microsoft/markitdown): examples of structure-aware
  Markdown processing.
 
### 3. Tokenization and retrieval
 
- **Introduction to Information Retrieval** (Manning, Raghavan, Schutze,
  https://nlp.stanford.edu/IR-book/pdf/irbookonlinereading.pdf): theory behind
  term frequency, inverse document frequency, and ranking.
- **GeeksforGeeks, "What is BM25"**
  (https://www.geeksforgeeks.org/nlp/what-is-bm25-best-matching-25-algorithm/)
  and **kmwllc, "Understanding TF-IDF and BM25"**
  (https://kmwllc.com/index.php/2020/03/20/understanding-tf-idf-and-bm-25/):
  BM25 term-frequency saturation and length normalization.
- **bm25s** (https://github.com/xhluca/bm25s) and the `BM25` package: read to
  understand existing implementations; not used in the project.
- **Hugging Face, "Tokenizer summary"**
  (https://huggingface.co/transformers/v3.5.1/tokenizer_summary.html),
  **"Transformers 101: tokens, attention and beyond"**
  (https://medium.com/@mayanksultania/transformers-101-tokens-attention-and-beyond-b080a900ca6c),
  and the **OpenAI tiktoken cookbook**
  (https://developers.openai.com/cookbook/examples/how_to_count_tokens_with_tiktoken):
  background on tokens and vocabularies.
- **OpenAI GPT-2 `encoder.py`**
  (https://github.com/openai/gpt-2/blob/master/src/encoder.py) and
  **Python Tutorial, "regex split"**
  (https://www.pythontutorial.net/python-regex/python-regex-split/):
  background for regular-expression tokenization.
- **Python `collections.Counter`**
  (https://www.geeksforgeeks.org/python/counters-in-python-set-1/): used for
  term frequencies and document frequencies.
- **Understanding precision, recall and F-score at k**
  (https://krishnapullak.medium.com/understanding-precision-recall-and-f-score-at-k-in-recommender-systems-7146a0dce68e):
  background for recall@k. The project evaluation uses IoU >= 0.05 to match
  retrieved ranges against reference ranges.
- **Hybrid retrieval video**
  (https://www.youtube.com/watch?v=r0Dciuq0knU) and **"Improving RAG"**
  (https://www.youtube.com/watch?v=smGbeghV1JE): future ideas for combining
  lexical and semantic rankings; not implemented.
 
### 4. Generation with Qwen
 
- **Qwen3-0.6B model card and Qwen quickstart**
  (https://qwen.readthedocs.io/en/latest/getting_started/quickstart.html):
  loading the model, chat templates, and `enable_thinking`.
- **Hugging Face Transformers docs** (chat templating and text generation):
  model prompts, greedy decoding, and `max_new_tokens`.
- **Sentence Transformers** (https://www.sbert.net/) and **NLTK**
  (https://www.nltk.org/): explored for embeddings and text processing; not
  used in the final project.
 
### 5. Python tooling and implementation
 
- **Python Fire guide**
  (https://github.com/google/python-fire/blob/master/docs/guide.md): turning
  a class into a command-line interface.
- **Pydantic JSON validation**
  (https://pydantic.dev/docs/validation/dev/concepts/json/) and
  **PyNative, "Python JSON validation"**
  (https://pynative.com/python-json-validation/): validating JSON with
  `model_validate_json`.
- **Reading JSON and handling errors**
  (https://www.geeksforgeeks.org/python/read-json-file-using-python/).
- **`os.walk`** (https://www.geeksforgeeks.org/python/os-walk-python/,
  https://www.tutorialspoint.com/python/os_walk.htm): walking the vLLM tree
  and selecting `.py`, `.md`, and `.txt` files.
- **`os.makedirs`** (https://www.w3schools.com/python/ref_os_makedirs.asp)
  and **tqdm** (https://tqdm.github.io/): output folders and progress bars.
- **TOML** (https://toml.io/en/) and **uv docs, "Using uv with PyTorch"**
  (https://docs.astral.sh/uv/guides/integration/pytorch/): project configuration
  and the CPU-only PyTorch index.
- **MIT 15.773, "Hands-on deep learning"**
  (https://ocw.mit.edu/courses/15-773-hands-on-deep-learning-spring-2024/pages/syllabus/):
  background on language models.
 
### How AI was used
 
I wrote the code by hand first, then debugged it and made sure it worked. I
started using AI (Claude) after about half of the important work was done, for further
improvements and efficiency. Important AI usage areas:
 
* Choosing the best chunking strategy for Python files (AST split-then-merge)
  and finding bugs in the recursive splitter, after debugging them myself first.
* Diagnosing retrieval quality: tokenizer improvements, BM25 review, and
  checking dataset labels against the files.
* Learning Fire and structuring the CLI.
* Persisting the index, the Qwen prompt and grounding check, the `evaluate`
  command, performance debugging (float32, memory, disk space), the Makefile
  and `pyproject.toml`.
* Writing and structuring this README.
 