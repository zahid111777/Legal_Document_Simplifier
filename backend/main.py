from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import logging

from database import engine, Base, get_db
from models import User, Document, AnalysisResult, ChatMessage
from routers import auth, documents, chat, admin
from services.auth_service import get_current_user
from services.report_service import generate_report

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Legal Document Simplifier API",
    description="AI-powered legal document analysis",
    version="1.0.0"
)

# CORS - allow localhost and local network IP
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://192.168.100.45:3000",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
    "http://192.168.100.45:8000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(chat.router)
app.include_router(admin.router)


# Report endpoint (placed here because it returns StreamingResponse)
@app.get("/documents/{doc_id}/report", tags=["Documents"])
def download_report(
    doc_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    if doc.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="You do not have access to this document.")
    if not doc.is_analyzed:
        raise HTTPException(status_code=400, detail="Document has not been analyzed yet.")

    try:
        buffer = generate_report(doc_id, db)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate report: {str(e)}")

    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=analysis_report_{doc_id}.pdf"
        }
    )


@app.get("/")
def root():
    return {"message": "Legal Document Simplifier API", "status": "running"}
