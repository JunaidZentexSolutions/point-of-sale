from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import SessionLocal
from schemas.sales_order_item import SalesOrderItemCreate, SalesOrderItemUpdate, SalesOrderItemOut
from services.sales_order_item_service import (
    create_sales_order_item,
    get_all_sales_order_items,
    get_sales_order_item,
    update_sales_order_item,
    delete_sales_order_item
)

router = APIRouter(
    prefix="/sales-order-items",
    tags=["Sales Order Items"],
    responses={404: {"description": "Not found"}}
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post(
    "/",
    response_model=SalesOrderItemOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new sales order item",
    description="Add a product to a sales order with stock validation"
)
def create(data: SalesOrderItemCreate, db: Session = Depends(get_db)):
    try:
        return create_sales_order_item(db, data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )

@router.get(
    "/",
    response_model=list[SalesOrderItemOut],
    summary="Get all sales order items",
    description="Retrieve all sales order items"
)
def read_all(db: Session = Depends(get_db)):
    return get_all_sales_order_items(db)

@router.get(
    "/{item_id}",
    response_model=SalesOrderItemOut,
    summary="Get a sales order item",
    description="Retrieve a specific sales order item by ID"
)
def read_one(item_id: int, db: Session = Depends(get_db)):
    item = get_sales_order_item(db, item_id)
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sales order item not found"
        )
    return item

@router.put(
    "/{item_id}",
    response_model=SalesOrderItemOut,
    summary="Update a sales order item",
    description="Update sales order item details with stock validation"
)
def update(item_id: int, data: SalesOrderItemUpdate, db: Session = Depends(get_db)):
    try:
        updated = update_sales_order_item(db, item_id, data)
        if not updated:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Sales order item not found"
            )
        return updated
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )

@router.delete(
    "/{item_id}",
    response_model=SalesOrderItemOut,
    summary="Delete a sales order item",
    description="Delete a sales order item and restore product stock"
)
def delete(item_id: int, db: Session = Depends(get_db)):
    try:
        deleted = delete_sales_order_item(db, item_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Sales order item not found"
            )
        return deleted
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )