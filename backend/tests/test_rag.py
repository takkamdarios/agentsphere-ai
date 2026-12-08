"""RAG retrieval citation tests."""

from app.services.rag import retrieve


def test_retrieve_returns_traceable_citations_for_incident_query():
    hits = retrieve("incident triage license renewal ERP batch", limit=3, min_score=0.1)
    assert hits
    assert all(h.doc_id for h in hits)
    assert all(h.as_dict()["citation"].startswith("kb://") for h in hits)
    assert all(h.path.startswith("knowledge-base/") for h in hits)
    assert all(h.score > 0 for h in hits)


def test_retrieve_returns_empty_when_irrelevant():
    hits = retrieve("quantum teleportation banana smoothie recipe xyzzy", limit=3, min_score=0.2)
    assert hits == []
