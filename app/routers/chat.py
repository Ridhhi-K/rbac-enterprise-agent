from fastapi import APIRouter, Request
from app.schemas.chat import ChatRequest, ChatResponse

router = APIRouter()
@router.get("/health")
async def health_check():
    """
    Health check endpoint to verify that the application is running.
    """
    return {"status": "ok"}

@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: Request, chat_request: ChatRequest):
    """
    Endpoint to handle chat requests.
    """

    request_id = getattr(request.state, "request_id", None)
    
    return ChatResponse(response=f"Received your message: {chat_request.message}", request_id=request_id)