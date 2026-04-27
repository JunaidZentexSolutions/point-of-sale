from sqlalchemy.orm import Session
from models.company import Company
from schemas.company import CompanyCreate, CompanyUpdate

# Create or update the singleton company
def create_or_update_company(data: CompanyCreate, db: Session):
    company = db.query(Company).first()
    if company:
        # Update existing company with only provided fields
        for key, value in data.dict(exclude_unset=True).items():
            setattr(company, key, value)
        db.commit()
        db.refresh(company)
        return company
    else:
        # Create new company
        new_company = Company(**data.dict())
        db.add(new_company)
        db.commit()
        db.refresh(new_company)
        return new_company

# Get the single company
def get_company(db: Session):
    return db.query(Company).first()
