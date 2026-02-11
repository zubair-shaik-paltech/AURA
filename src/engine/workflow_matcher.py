import os
import json
import faiss
import numpy as np
from typing import Dict

from src.llms.embedding_client import EmbeddingClient
from src.engine.workflow_loader import WorkflowLoader

class WorkflowMatcher:
    def __init__(
        self,
        workflow_loader: WorkflowLoader,
        embedding_client: EmbeddingClient,
        index_path: str = "data/vector_store/workflows.index",
        meta_path: str = "data/vector_store/workflows_meta.json"
    ):
        self.workflow_loader = workflow_loader
        self.embedding_client = embedding_client
        self.index_path = index_path
        self.meta_path = meta_path

        self.index = None
        self.workflow_map = {}

        self._load_or_build_index()

    # ---------------- PUBLIC API ---------------- #

    def match_workflow(self, test_step: str) -> str:
        query_embedding = self.embedding_client.embed_query(test_step)
        query_vector = np.array([query_embedding]).astype("float32")

        distances, indices = self.index.search(query_vector, k=1)
        best_match_index = indices[0][0]

        return self.workflow_map.get(str(best_match_index))

    # ---------------- INTERNAL ---------------- #

    def _load_or_build_index(self):
        if os.path.exists(self.index_path) and os.path.exists(self.meta_path):
            self._load_index()
        else:
            self._build_and_store_index()

    def _build_and_store_index(self):
        print("Building workflow vector index...")

        workflows = self.workflow_loader.get_all_workflows()

        texts = []
        workflow_names = []

        for workflow_name, workflow_def in workflows.items():
            text_representation = self._workflow_to_text(workflow_def)
            texts.append(text_representation)
            workflow_names.append(workflow_name)

        embeddings = self.embedding_client.embed_documents(texts)
        embeddings_np = np.array(embeddings).astype("float32")

        dimension = embeddings_np.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(embeddings_np)

        self.workflow_map = {str(i): workflow_names[i] for i in range(len(workflow_names))}

        os.makedirs(os.path.dirname(self.index_path), exist_ok=True)

        faiss.write_index(self.index, self.index_path)

        with open(self.meta_path, "w", encoding="utf-8") as f:
            json.dump(self.workflow_map, f, indent=2)

        print("Workflow vector index built and saved.")

    def _load_index(self):
        print("Loading existing workflow vector index...")

        self.index = faiss.read_index(self.index_path)

        with open(self.meta_path, "r", encoding="utf-8") as f:
            self.workflow_map = json.load(f)

        print("Workflow vector index loaded.")

    def _workflow_to_text(self, workflow_def: Dict) -> str:
        parts = []

        parts.append(f"Workflow Name: {workflow_def.get('workflow_name', '')}")
        parts.append(f"Description: {workflow_def.get('workflow_description', '')}")

        steps = workflow_def.get("steps", [])
        for step in steps:
            parts.append(f"Action: {step.get('action', '')} Target: {step.get('target', '')}")

        outcomes = workflow_def.get("outcomes", [])
        for outcome in outcomes:
            parts.append(f"Outcome: {outcome.get('case', '')}")

        return " ".join(parts)


if __name__ == "__main__":
    # test_workflow_matcher.py

    from .workflow_loader import WorkflowLoader
    from src.llms.embedding_client import EmbeddingClient

    loader = WorkflowLoader("data/workflows")
    loader.load_workflows()

    embedding_client = EmbeddingClient()
    matcher = WorkflowMatcher(loader, embedding_client)

    print(matcher.match_workflow("Login to the application"))
    print(matcher.match_workflow("Add Sauce Labs Backpack to cart"))
