import logging, time
from server import lifespan
from schemas.embedder import *
from config.settings import settings
from fastapi import FastAPI, Request
from services.embedder import EmbedderManager
from fastapi.middleware.cors import CORSMiddleware

# Configuración de logging
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger("api")

app = FastAPI(
    title="Embedding Micro Service",
    description="Micro servicio dedicado a ser un embedder central siguiendo el molde de Open AI",
    lifespan=lifespan
)

# Soporte para CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def timer(request: Request, call_next):
    start_time = time.perf_counter()
    client_ip = request.client.host if request.client else "unknown"
    
    response = await call_next(request)
    process_time = time.perf_counter() - start_time
    
    logger.info(f"IP: {client_ip} | Path: {request.url.path} | Time: {process_time:.4f}s")
    response.headers["X-Process-Time"] = f"{process_time:.4f}s"
    
    return response

@app.get("/health",status_code=200, summary="Checkea el estado del microservicio")
async def health():
    return {"status": "ok", "model": settings.MODEL_NAME}


@app.post("/v1/embeddings", response_model=EmbedResponse)
async def create_embeddings(
    request: EmbedRequest
):  
    return await EmbedderManager(request, app.state.lock,app.state.model).execute()

