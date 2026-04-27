from sqlalchemy.orm import Session
from models.unit import Unit
from models.product import Product
from schemas.unit import UnitCreate, UnitUpdate
from fastapi import HTTPException
from typing import List, Optional


# ========== CREATE ==========
def create_unit(data: UnitCreate, db: Session) -> Unit:
    """
    Create a new unit.
    If a unit with same name exists but is inactive, it will be reactivated.
    """
    existing = db.query(Unit).filter(Unit.name == data.name).first()

    # Pydantic v2: safe dump
    payload = data.model_dump()

    if existing:
        if not existing.is_active:
            existing.is_active = True

            # Update allowed fields
            existing.name = payload.get("name", existing.name)
            existing.item = payload.get("item", existing.item)
            existing.description = payload.get("description", existing.description)

            db.commit()
            db.refresh(existing)
            return existing

        raise HTTPException(
            status_code=400,
            detail=f"Unit '{data.name}' already exists and is active."
        )

    # Create new unit (only model fields)
    new_unit = Unit(
        name=payload["name"],
        item=payload["item"],
        description=payload.get("description"),
        is_active=payload.get("is_active", True),
    )

    db.add(new_unit)
    db.commit()
    db.refresh(new_unit)
    return new_unit


# ========== READ ==========
def list_units(db: Session, include_inactive: bool = False) -> List[Unit]:
    """
    Get all units. By default returns only active units.
    """
    query = db.query(Unit)
    if not include_inactive:
        query = query.filter(Unit.is_active == True)
    return query.order_by(Unit.name).all()


def get_unit(unit_id: int, db: Session) -> Unit:
    """
    Get a specific unit by ID
    """
    unit = db.query(Unit).filter(Unit.id == unit_id).first()
    if not unit:
        raise HTTPException(status_code=404, detail=f"Unit with ID {unit_id} not found")
    return unit


def get_unit_by_name(name: str, db: Session) -> Optional[Unit]:
    """
    Get unit by name (case-insensitive)
    """
    return db.query(Unit).filter(Unit.name.ilike(name)).first()


# ========== UPDATE ==========
def update_unit(unit_id: int, data: UnitUpdate, db: Session) -> Unit:
    """
    Update an existing unit
    """
    unit = db.query(Unit).filter(Unit.id == unit_id).first()
    if not unit:
        raise HTTPException(status_code=404, detail=f"Unit with ID {unit_id} not found")

    payload = data.model_dump(exclude_unset=True)

    # If name is being changed, check conflict
    if "name" in payload and payload["name"] != unit.name:
        existing = db.query(Unit).filter(
            Unit.name == payload["name"],
            Unit.id != unit_id
        ).first()
        if existing:
            raise HTTPException(
                status_code=400,
                detail=f"Unit with name '{payload['name']}' already exists"
            )

    allowed_fields = {"name", "item", "description", "is_active"}
    for field, value in payload.items():
        if field in allowed_fields:
            setattr(unit, field, value)

    db.commit()
    db.refresh(unit)
    return unit


# ========== DELETE / DEACTIVATE ==========
def delete_unit(
    unit_id: int,
    db: Session,
    force_delete: bool = False,
    reassign_to_unit_id: Optional[int] = None
) -> dict:
    """
    Delete or deactivate a unit.

    Options:
    1. Soft delete (default): is_active=False
    2. Force delete: Permanently delete and set product.unit_id = NULL
    3. Reassign: Reassign all products to another unit before deleting
    """
    unit = db.query(Unit).filter(Unit.id == unit_id).first()
    if not unit:
        raise HTTPException(status_code=404, detail=f"Unit with ID {unit_id} not found")

    product_count = db.query(Product).filter(Product.unit_id == unit_id).count()

    if product_count > 0:
        if force_delete and reassign_to_unit_id:
            reassign_unit = db.query(Unit).filter(Unit.id == reassign_to_unit_id).first()
            if not reassign_unit:
                raise HTTPException(
                    status_code=404,
                    detail=f"Reassign unit with ID {reassign_to_unit_id} not found"
                )

            db.query(Product).filter(Product.unit_id == unit_id).update({"unit_id": reassign_to_unit_id})
            db.delete(unit)
            message = f"Unit deleted. {product_count} products reassigned to '{reassign_unit.name}'."

        elif force_delete:
            db.query(Product).filter(Product.unit_id == unit_id).update({"unit_id": None})
            db.delete(unit)
            message = f"Unit permanently deleted. {product_count} products now have no unit."

        else:
            unit.is_active = False
            message = f"Unit deactivated. It is still used by {product_count} product(s)."
    else:
        if force_delete:
            db.delete(unit)
            message = "Unit permanently deleted (was not used by any products)."
        else:
            unit.is_active = False
            message = "Unit deactivated (was not used by any products)."

    db.commit()
    return {"detail": message, "unit_id": unit_id, "products_affected": product_count}


# ========== RESTORE ==========
def restore_unit(unit_id: int, db: Session) -> Unit:
    """
    Restore a deactivated unit
    """
    unit = db.query(Unit).filter(Unit.id == unit_id).first()
    if not unit:
        raise HTTPException(status_code=404, detail=f"Unit with ID {unit_id} not found")

    if unit.is_active:
        raise HTTPException(status_code=400, detail="Unit is already active")

    existing = db.query(Unit).filter(
        Unit.name == unit.name,
        Unit.is_active == True,
        Unit.id != unit_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail=f"An active unit with name '{unit.name}' already exists (ID: {existing.id}). "
                   f"Please rename this unit before restoring."
        )

    unit.is_active = True
    db.commit()
    db.refresh(unit)
    return unit


# ========== BULK OPERATIONS ==========
def bulk_deactivate_units(unit_ids: List[int], db: Session) -> dict:
    result = db.query(Unit).filter(Unit.id.in_(unit_ids)).update(
        {Unit.is_active: False},
        synchronize_session=False
    )
    db.commit()
    return {"detail": f"{result} units deactivated", "count": result}


def bulk_delete_units(unit_ids: List[int], db: Session) -> dict:
    used_units = []
    for uid in unit_ids:
        count = db.query(Product).filter(Product.unit_id == uid).count()
        if count > 0:
            used_units.append(uid)

    if used_units:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot delete units {used_units} - they are used by products. Use deactivate instead."
        )

    result = db.query(Unit).filter(Unit.id.in_(unit_ids)).delete(synchronize_session=False)
    db.commit()
    return {"detail": f"{result} units permanently deleted", "count": result}


# ========== UTILITY FUNCTIONS ==========
def get_unit_usage_stats(unit_id: int, db: Session) -> dict:
    unit = db.query(Unit).filter(Unit.id == unit_id).first()
    if not unit:
        raise HTTPException(status_code=404, detail=f"Unit with ID {unit_id} not found")

    products = db.query(Product).filter(Product.unit_id == unit_id).all()

    product_details = [
        {"id": p.id, "name": p.name, "sku": p.sku, "stock": p.current_stock}
        for p in products
    ]

    return {
        "unit": {
            "id": unit.id,
            "name": unit.name,
            "item": unit.item,
            "description": unit.description,
            "is_active": unit.is_active
        },
        "usage": {
            "total_products": len(products),
            "products": product_details,
            "has_usage": len(products) > 0
        }
    }


def search_units(db: Session, search_term: str = None, is_active: bool = None) -> List[Unit]:
    query = db.query(Unit)

    if search_term:
        search = f"%{search_term}%"
        query = query.filter(Unit.name.ilike(search))

    if is_active is not None:
        query = query.filter(Unit.is_active == is_active)

    return query.order_by(Unit.name).all()
