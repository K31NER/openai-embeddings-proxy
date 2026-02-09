import logging
from threading import Lock
from anyio import to_thread
from fastapi import HTTPException
from sentence_transformers import SentenceTransformer
from schemas.embedder import EmbedRequest, EmbedResponse, EmbeddingData

logger = logging.getLogger("api")

class EmbedderManager:
    def __init__(self, request: EmbedRequest, lock: Lock, model: SentenceTransformer):
        self.request = request
        self.model = model
        self.lock = lock

    async def execute(self) -> EmbedResponse:
        """Orquestador de la generación de embeddings"""
        input_data = self.request.input
        
        # Metemos el texto en una lista
        original_texts = [input_data] if isinstance(input_data, str) else input_data
        
        # Validamos si la lista esta vacia
        if not original_texts:
            raise HTTPException(status_code=400, detail="No input provided")
        
        # Procesamos el texto agregando 'passage'
        processed_texts = [f"passage: {t}" if (t and str(t).strip()) else "passage: " for t in original_texts]
        
        try:
            # Generamos los vectors
            vectors_array = await to_thread.run_sync(self._encode, processed_texts) 
            
            # Contamos los tokens
            prompt_tokens = await to_thread.run_sync(self._count_tokens, original_texts)
            
            # Volvemos los vectores en una lista de python
            embeddings_list = vectors_array.tolist()
        except Exception as e:
            logger.error(f"Error en la codificación: {e}")
            raise HTTPException(status_code=500, detail=f"Model encoding failed: {e}")
        
        # Devolvemos en formato Open AI
        return self._openai_format(embeddings_list, prompt_tokens)
        
    def _count_tokens(self, texts: list) -> int:
        """Conteo de tokens en hilo separado"""
        return sum(len(self.model.tokenizer.encode(t)) for t in texts)

    def _encode(self, texts: list):
        """Generación de vectores en hilo separado con Lock"""
        with self.lock: # Evita condicion de carrera
            
            # Pasamos el texto al modelo para generar los embeddings
            return self.model.encode(
                texts,
                normalize_embeddings=True,
                batch_size=32,
                show_progress_bar=False
            )
    
    def _openai_format(self, embeddings_list: list, prompt_tokens: int) -> EmbedResponse:
        """Construcción de la respuesta compatible con OpenAI"""
        data = [
            EmbeddingData(object="embedding", embedding=vec, index=i) 
            for i, vec in enumerate(embeddings_list)
        ]
        
        logger.info(f"Embeddings: {len(data)} textos | Tokens: {prompt_tokens}")
        
        return EmbedResponse(
            object="list",
            data=data,
            model=self.request.model,
            usage={
                "prompt_tokens": prompt_tokens,
                "total_tokens": prompt_tokens
            }
        )