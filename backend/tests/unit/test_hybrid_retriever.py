import pytest

from app.retrieval.bm25_retriever import BM25Retriever
from app.retrieval.hybrid_retriever import HybridRetriever

from app.retrieval.schemas import (
    DocumentChunk,
    RetrievalHit
)


def make_chunk(
    chunk_id,
    text="NeuroRoute inference"
):

    return DocumentChunk(
        chunk_id=chunk_id,
        document_id="test-document",
        filename="report.txt",
        page_number=1,
        chunk_index=0,
        text=text
    )


def make_hit(
    chunk_id,
    rank,
    method
):

    return RetrievalHit(
        chunk=make_chunk(chunk_id),
        score=0.5,
        rank=rank,
        retrieval_method=method
    )


def test_bm25_keyword_match():
    chunks = [
        make_chunk(
            "a",
            "Revenue increased in December"
        ),
        make_chunk(
            "b",
            "Temperature monitoring system"
        ),
        make_chunk(
            "c",
            "Machine learning architecture"
        )
    ]

    hits = BM25Retriever().search(
        "Revenue",
        chunks
    )

    assert len(hits) == 1
    assert hits[0].chunk.chunk_id == "a"


def test_bm25_no_matches():
    hits = BM25Retriever().search(
        "elephant",
        [make_chunk("a")]
    )

    assert hits == []


def test_bm25_empty_corpus():
    assert BM25Retriever().search(
        "AI",
        []
    ) == []


def test_fusion_deduplicates():
    vector = [
        make_hit("a", 1, "VECTOR")
    ]

    keyword = [
        make_hit("a", 1, "BM25")
    ]

    results = HybridRetriever().fuse(
        vector,
        keyword
    )

    assert len(results) == 1


def test_rrf_score():
    results = HybridRetriever(
        rrf_k=60
    ).fuse(
        [make_hit("a", 1, "VECTOR")],
        [make_hit("a", 1, "BM25")]
    )

    assert results[0].score == pytest.approx(
        2 / 61
    )


def test_fusion_ranking():
    results = HybridRetriever().fuse(
        [
            make_hit("a", 1, "VECTOR"),
            make_hit("b", 2, "VECTOR")
        ],
        [
            make_hit("b", 1, "BM25"),
            make_hit("c", 2, "BM25")
        ]
    )

    assert results[0].chunk.chunk_id == "b"


def test_fusion_top_k():
    results = HybridRetriever().fuse(
        [
            make_hit("a", 1, "VECTOR"),
            make_hit("b", 2, "VECTOR")
        ],
        [],
        top_k=1
    )

    assert len(results) == 1


def test_single_retriever_results():
    results = HybridRetriever().fuse(
        [],
        [
            make_hit("a", 1, "BM25")
        ]
    )

    assert len(results) == 1

    assert results[0].retrieval_method == (
        "HYBRID"
    )


def test_empty_fusion():
    assert HybridRetriever().fuse(
        [],
        []
    ) == []