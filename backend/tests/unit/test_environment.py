import sys
import sqlite3
import importlib

import pytest


def test_python_version():
    assert sys.version_info[:2] == (3, 12)


@pytest.mark.parametrize(
    "module_name",
    [
        "fastapi",
        "uvicorn",
        "pydantic",
        "pydantic_settings",
        "dotenv",
        "langchain_core",
        "langgraph",
        "networkx",
        "openai",
        "groq",
        "httpx",
        "tenacity",
        "sqlalchemy",
        "alembic",
        "chromadb",
        "rank_bm25",
        "pypdf",
        "numpy",
        "pandas",
    ],
)
def test_dependency_import(module_name):
    module = importlib.import_module(module_name)
    assert module is not None


def test_sqlite_connection():
    with sqlite3.connect(":memory:") as connection:
        result = connection.execute("SELECT 1").fetchone()

    assert result == (1,)


def test_networkx_dag():
    import networkx as nx

    graph = nx.DiGraph()

    graph.add_edges_from(
        [
            ("start", "inference"),
            ("inference", "end"),
        ]
    )

    assert nx.is_directed_acyclic_graph(graph)


def test_sqlalchemy_connection():
    from sqlalchemy import create_engine, text

    engine = create_engine("sqlite:///:memory:")

    try:
        with engine.connect() as connection:
            result = connection.execute(
                text("SELECT 1")
            ).scalar()

        assert result == 1
    finally:
        engine.dispose()