
import math

from types import SimpleNamespace
from src.Base.model import Document, Tokenized_data, ChunkNode, data
from src.Engine.retrieval import BM25_retrieval


def create_node(words, vocabulary):
    text = " ".join(words)
    tokens = [vocabulary.add_token(word) for word in words]

    node = ChunkNode(
        text=text,
        file_path="test.txt",
        char_count=len(text),
        start_index=0,
        end_index=len(text),
    )

    return Tokenized_data(tokens, node)


def get_idf_values(bm25, query_terms):
    return {
        token_id: bm25.IDF(token_id)
        for token_id in set(query_terms)
    }


def test_idf():
    vocabulary = data()

    documents = [
        Document("A", [create_node(["physics", "particle"], vocabulary)]),
        Document("B", [create_node(["physics", "quantum"], vocabulary)]),
        Document("C", [create_node(["astronomy", "particle"], vocabulary)]),
    ]

    bm25 = BM25_retrieval(vocabulary, documents, [])

    physics_id = vocabulary.index_list["physics"]
    expected = math.log(1.6)

    assert math.isclose(
        bm25.IDF(physics_id),
        expected,
        rel_tol=1e-9,
    )


def test_score():
    vocabulary = data()

    documents = [
        Document("A", [create_node(["physics", "particle"], vocabulary)]),
        Document("B", [create_node(["physics", "quantum"], vocabulary)]),
        Document("C", [create_node(["astronomy", "particle"], vocabulary)]),
    ]

    bm25 = BM25_retrieval(vocabulary, documents, [])

    physics_id = vocabulary.index_list["physics"]
    expected = math.log(1.6)
    idf_values = get_idf_values(bm25, [physics_id])

    score_a = bm25.score(
        documents[0].data_nodes[0], [physics_id], idf_values
    )
    score_b = bm25.score(
        documents[1].data_nodes[0], [physics_id], idf_values
    )
    score_c = bm25.score(
        documents[2].data_nodes[0], [physics_id], idf_values
    )

    assert math.isclose(score_a, expected, rel_tol=1e-9)
    assert math.isclose(score_b, expected, rel_tol=1e-9)
    assert score_c == 0


def test_term_frequency():
    vocabulary = data()

    documents = [
        Document("A", [create_node(["physics", "particle"], vocabulary)]),
        Document("B", [create_node(["physics", "physics"], vocabulary)]),
    ]

    bm25 = BM25_retrieval(vocabulary, documents, [])

    physics_id = vocabulary.index_list["physics"]
    idf_values = get_idf_values(bm25, [physics_id])

    score_a = bm25.score(
        documents[0].data_nodes[0], [physics_id], idf_values
    )
    score_b = bm25.score(
        documents[1].data_nodes[0], [physics_id], idf_values
    )

    assert score_b > score_a


def test_length_normalization():
    vocabulary = data()

    documents = [
        Document("A", [create_node(["physics", "particle"], vocabulary)]),
        Document(
            "B",
            [create_node(
                ["physics", "particle", "quantum", "astronomy"],
                vocabulary,
            )],
        ),
    ]

    bm25 = BM25_retrieval(vocabulary, documents, [])

    physics_id = vocabulary.index_list["physics"]
    idf_values = get_idf_values(bm25, [physics_id])

    score_short = bm25.score(
        documents[0].data_nodes[0],
        [physics_id],
        idf_values,
    )

    score_long = bm25.score(
        documents[1].data_nodes[0],
        [physics_id],
        idf_values,
    )

    assert score_short > score_long


def test_multiple_query_terms():
    vocabulary = data()

    documents = [
        Document("A", [create_node(["physics", "particle"], vocabulary)]),
        Document("B", [create_node(["physics", "quantum"], vocabulary)]),
    ]

    bm25 = BM25_retrieval(vocabulary, documents, [])

    physics_id = vocabulary.index_list["physics"]
    particle_id = vocabulary.index_list["particle"]

    idf_physics = get_idf_values(bm25, [physics_id])
    idf_both = get_idf_values(bm25, [physics_id, particle_id])

    score_physics = bm25.score(
        documents[0].data_nodes[0],
        [physics_id],
        idf_physics,
    )

    score_both = bm25.score(
        documents[0].data_nodes[0],
        [physics_id, particle_id],
        idf_both,
    )

    assert score_both > score_physics


def test_unknown_query_term():
    vocabulary = data()

    documents = [
        Document("A", [create_node(["physics", "particle"], vocabulary)]),
    ]

    bm25 = BM25_retrieval(vocabulary, documents, [])

    unknown_id = vocabulary.add_token("biology")
    idf_values = get_idf_values(bm25, [unknown_id])

    score = bm25.score(
        documents[0].data_nodes[0],
        [unknown_id],
        idf_values,
    )

    assert score == 0


def test_retrieval_ranking():
    vocabulary = data()

    documents = [
        Document("A", [create_node(["physics", "particle"], vocabulary)]),
        Document("B", [create_node(["astronomy", "stars"], vocabulary)]),
        Document("C", [create_node(["physics", "quantum"], vocabulary)]),
    ]

    questions = [
        SimpleNamespace(question="physics")
    ]

    bm25 = BM25_retrieval(vocabulary, documents, questions)

    results = bm25.query_score[0]

    assert len(results) == 2

    scores = [score for score, node in results]
    assert scores == sorted(scores, reverse=True)

    retrieved_texts = {node.text for score, node in results}

    assert "physics particle" in retrieved_texts
    assert "physics quantum" in retrieved_texts
    assert "astronomy stars" not in retrieved_texts


def test_retrieval_order():
    vocabulary = data()

    documents = [
        Document("A", [create_node(["physics"], vocabulary)]),
        Document("B", [create_node(["physics", "particle"], vocabulary)]),
        Document("C", [create_node(["astronomy"], vocabulary)]),
    ]

    questions = [
        SimpleNamespace(question="physics particle")
    ]

    bm25 = BM25_retrieval(vocabulary, documents, questions)

    results = bm25.query_score[0]

    assert results[0][1].text == "physics particle"
    assert results[1][1].text == "physics"


def test_duplicate_query_terms():
    vocabulary = data()

    documents = [
        Document("A", [create_node(["physics", "particle"], vocabulary)]),
    ]

    single_query = [
        SimpleNamespace(question="physics")
    ]

    duplicate_query = [
        SimpleNamespace(question="physics physics")
    ]

    result_single = BM25_retrieval(
        vocabulary, documents, single_query
    )

    result_duplicate = BM25_retrieval(
        vocabulary, documents, duplicate_query
    )

    score_single = result_single.query_score[0][0][0]
    score_duplicate = result_duplicate.query_score[0][0][0]

    assert math.isclose(score_single, score_duplicate)
