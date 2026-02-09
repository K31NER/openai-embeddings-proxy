# OpenAI Embeddings Proxy

Este proyecto es un microservicio desarrollado en FastAPI que actúa como un proxy de embeddings compatible con la API de OpenAI. Permite exponer cualquier modelo de embedding personalizado (como los de Hugging Face) y utilizarlo como un reemplazo directo (*drop-in replacement*) en diversas aplicaciones simplemente cambiando la URL base.

## Características

- **Compatibilidad Total**: Sigue la estructura de la API de OpenAI (`/v1/embeddings`).
- **Flexible**: Fácil de integrar con cualquier modelo local o remoto.
- **Microservicio**: Preparado para ser desplegado con Docker.

## Ejemplo de Integración

Este proxy es compatible con múltiples frameworks (como LangChain, LlamaIndex, Haystack, etc.). Aquí tienes un ejemplo de integración utilizando **Agno**:

```python
from agno.knowledge.embedder.openai import OpenAIEmbedder

embedder = OpenAIEmbedder(
    base_url="http://localhost:8000/v1",
    api_key="sk-no-necesaria",
    id="intfloat/e5-small-v2"
)
```

> **Nota**: Funciona con cualquier framework que soporte el cambio de `base_url` en clientes de OpenAI.

