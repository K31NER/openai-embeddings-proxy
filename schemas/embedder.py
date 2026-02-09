from typing import List, Union, Optional
from pydantic import BaseModel, Field

class EmbedRequest(BaseModel):
    input: Union[str, List[str]]
    model: str

class EmbeddingData(BaseModel):
    object: str = "embedding"
    embedding: List[float]
    index: int

class EmbedResponse(BaseModel):
    object: str = "list"
    data: List[EmbeddingData]
    model: str
    usage: dict = Field(default_factory=lambda: {"prompt_tokens": 0, "total_tokens": 0})
