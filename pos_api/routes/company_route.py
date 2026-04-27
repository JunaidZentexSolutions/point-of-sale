from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from database import SessionLocal
from schemas.company import CompanyCreate, Company
from services.company_service import create_or_update_company, get_company
import shutil
import os

router = APIRouter(prefix="/company", tags=["Company"])  # singular

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Path jahan logos store honge
UPLOAD_DIR = "uploads/logos"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Create or update the singleton company with optional logo
@router.post("/", response_model=Company)
def create_or_update(
    name: str = Form(...),
    address: str = Form(None),
    phone: str = Form(None),
    email: str = Form(None),
    is_active: bool = Form(True),
    logo: UploadFile | None = File(None),
    db: Session = Depends(get_db)
):
    # Form data se Pydantic object create karo
    data = CompanyCreate(
        name=name,
        address=address,
        phone=phone,
        email=email,
        is_active=is_active
    )

    # Handle logo upload
    if logo:
        file_path = os.path.join(UPLOAD_DIR, logo.filename)
        with open(file_path, "wb") as f:
            shutil.copyfileobj(logo.file, f)
        data.image_path = file_path

    return create_or_update_company(data, db)

# Get the single company
@router.get("/", response_model=Company)
def read(db: Session = Depends(get_db)):
    company = get_company(db)
    if not company:
        raise HTTPException(status_code=404, detail="No company registered yet")
    return company
