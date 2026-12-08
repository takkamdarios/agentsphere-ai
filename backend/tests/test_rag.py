"""RAG retrieval citation tests."""

from app.services.rag import retrieve


def test_retrieve_returns_traceable_citations_for_incident_query():
    hits = retrieve("incident triage license renewal ERP batch", limit=3)
    assert hits
    assert all(h.doc_id for h in hits)
    assert all(h.as_dict()["citation"].startswith("kb://") for h in hits)
    assert all(h.path.startswith("knowledge-base/") for h in hits)
    assert any("playbook" in h.doc_id or "Support" in h.title for h in hits)
