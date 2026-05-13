import faiss
import numpy as np
import os
from openai import AsyncOpenAI

client = AsyncOpenAI() if os.getenv("OPENAI_API_KEY") else None

class VectorDBManager:
    def __init__(self, dimension: int = 1536):
        # 1536 is standard for OpenAI text-embedding-3-small
        self.dimension = dimension
        self.index = faiss.IndexFlatL2(self.dimension)
        self.document_map = {} # Maps internal ID to text content (e.g. CV sections)
        self.current_id = 0

    async def get_embedding(self, text: str) -> list[float]:
        if not client:
            return [0.0] * self.dimension
        response = await client.embeddings.create(
            input=text,
            model="text-embedding-3-small"
        )
        return response.data[0].embedding

    async def add_document(self, content: str):
        """ Embeds a document (like CV) and adds to index. """
        embedding = await self.get_embedding(content)
        vector = np.array([embedding], dtype=np.float32)
        self.index.add(vector)
        self.document_map[self.current_id] = content
        self.current_id += 1

    async def search(self, query: str, top_k: int = 3) -> list[str]:
        """ Semantic search for relevant CV facts """
        if self.index.ntotal == 0:
            return []
            
        embedding = await self.get_embedding(query)
        vector = np.array([embedding], dtype=np.float32)
        distances, indices = self.index.search(vector, top_k)
        
        results = []
        for i in indices[0]:
            if i != -1 and i in self.document_map:
                results.append(self.document_map[i])
        return results

# Singleton instance matching the application lifecycle
faiss_db = VectorDBManager()
