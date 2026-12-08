"""RAG relevance threshold and local embedding ranking tests."""

from app.services.embeddings import cosine_similarity, embed_text
from app.services.rag import build_chunks_for_document, retrieve, retrieve_semantic_from_chunks


def test_irrelevant_query_returns_empty():
    assert retrieve("zzzz unrelated quantum flamingo ballet", min_score=0.2) == []


def test_relevant_query_returns_citations():
    hits = retrieve("incident triage ERP performance", limit=3, min_score=0.05)
    assert hits
    assert all(h.score >= 0.05 for h in hits)
    assert all(h.as_dict()["citation"].startswith("kb://") for h in hits)


def test_local_embeddings_rank_related_chunk_higher():
    chunks = build_chunks_for_document(
        "erp-guide",
        "ERP Operations",
        "EuroTrans ERP invoice posting and license utilization procedures.",
        "synthetic/erp.md",
    )
    chunks += build_chunks_for_document(
        "cafeteria",
        "Cafeteria Menu",
        "Soup of the day and sandwich options for the Brussels office.",
        "synthetic/cafe.md",
    )
    hits = retrieve_semantic_from_chunks(
        "ERP invoice posting license risk",
        chunks,
        limit=1,
        min_score=0.01,
    )
    assert hits
    assert hits[0].doc_id == "erp-guide"
    assert hits[0].method == "embedding"


def test_embedding_vectors_unit_length():
    vec = embed_text("application health license renewal")
    assert len(vec) == 384
    assert abs(sum(v * v for v in vec) - 1.0) < 1e-6
    assert cosine_similarity(vec, vec) > 0.99
