import threading,torch
from fastapi import FastAPI
from config.settings import settings
from contextlib import asynccontextmanager
from sentence_transformers import SentenceTransformer


@asynccontextmanager
async def lifespan(app: FastAPI):
    
    print("Iniciando servidor....", flush=True)
    torch.set_num_threads(1)
    
    model_name = settings.MODEL_NAME
    
    print(f"Cargando Embedder: {model_name}....", flush=True)
    
    app.state.model = SentenceTransformer(model_name)
    app.state.lock = threading.Lock()
    
    print("Modelo cargado con exito", flush=True)
    
    
    yield