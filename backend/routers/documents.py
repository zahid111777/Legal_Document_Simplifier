import os
import uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status, BackgroundTasks
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.document import Document
from models.analysis import AnalysisResult
from schemas.document import DocumentResponse, DocumentDetail
from schemas.analysis import AnalysisResultResponse, AnalysisStatusResponse
from services.auth_service import get_current_user
from services.extraction_service import extract_text, get_file_type, ALLOWED_EXTENSIONS, MAX_FILE_SIZE
from services.analysis_service import run_full_analysis

router = APIRouter(prefix="/documents", tags=["Documents"])

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Validate extension
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Accepted: PDF, DOCX, TXT, PNG, JPG."
        )

    # Read and validate size
    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File size exceeds 10MB limit.")

    # Save file
    file_type = get_file_type(file.filename)
    unique_filename = f"{uuid.uuid4()}{ext}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)

    with open(file_path, "wb") as f:
        f.write(contents)

    # Extract text
    extracted_text = extract_text(file_path, file_type)

    if not extracted_text or len(extracted_text.strip()) < 50:
        os.remove(file_path)
        raise HTTPException(
            status_code=422,
            detail="Could not extract text from this document. Please upload a clearer file."
        )

    # Create document record
    doc = Document(
        user_id=current_user.id,
        original_filename=file.filename,
        file_type=file_type,
        extracted_text=extracted_text
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    return doc


@router.post("/{doc_id}/analyze", response_model=AnalysisStatusResponse)
def analyze_document(
    doc_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    if doc.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="You do not have access to this document.")

    if doc.is_analyzed:
        # Return existing results
        results = db.query(AnalysisResult).filter(AnalysisResult.document_id == doc_id).all()
        return AnalysisStatusResponse(
            document_id=doc_id,
            is_analyzed=True,
            risk_score=doc.risk_score,
            results=[AnalysisResultResponse.model_validate(r) for r in results]
        )

    try:
        risk_score = run_full_analysis(doc_id, doc.extracted_text, db)
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"AI analysis service is temporarily unavailable. Please try again. Error: {str(e)}")

    db.refresh(doc)
    results = db.query(AnalysisResult).filter(AnalysisResult.document_id == doc_id).all()

    return AnalysisStatusResponse(
        document_id=doc_id,
        is_analyzed=True,
        risk_score=risk_score,
        results=[AnalysisResultResponse.model_validate(r) for r in results]
    )


@router.get("/{doc_id}/results", response_model=AnalysisStatusResponse)
def get_results(
    doc_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    if doc.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="You do not have access to this document.")

    results = db.query(AnalysisResult).filter(AnalysisResult.document_id == doc_id).all()

    return AnalysisStatusResponse(
        document_id=doc_id,
        is_analyzed=doc.is_analyzed,
        risk_score=doc.risk_score,
        results=[AnalysisResultResponse.model_validate(r) for r in results]
    )


@router.get("/my", response_model=list[DocumentResponse])
def get_my_documents(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    docs = db.query(Document).filter(
        Document.user_id == current_user.id
    ).order_by(Document.upload_date.desc()).all()
    return docs


@router.delete("/{doc_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    doc_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    if doc.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="You do not have access to this document.")

    db.delete(doc)
    db.commit()
