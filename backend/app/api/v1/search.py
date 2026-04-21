from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session

from app.database import get_db
from app.core import (
    success_response,
    limiter
)
from app.services import pet_service, product_service
from app.schemas.pet import PetPublic
from app.schemas.product import ProductPublic

router = APIRouter(prefix="/search", tags=["搜索"])


@router.get("")
@router.get("/")
@limiter.limit("20/minute")
def search(
    request: Request,
    q: str = Query(..., min_length=1),
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    pets = pet_service.get_pets(db, skip=0, limit=limit, search=q)
    products = product_service.get_products(db, skip=0, limit=limit, search=q, is_active=1)
    
    result: Dict[str, Any] = {
        "pets": [PetPublic.model_validate(pet) for pet in pets],
        "products": [
            ProductPublic(
                id=p.id,
                name=p.name,
                image_url=p.image_url,
                description=p.description,
                price=p.price,
                original_price=p.original_price,
                stock=p.stock,
                category_id=p.category_id,
                category=p.category.name if p.category else None,
                category_name=p.category.name if p.category else None,
                is_featured=p.is_featured,
                is_active=p.is_active,
                sales_count=p.sales_count,
                created_at=p.created_at,
                updated_at=p.updated_at
            ) for p in products
        ],
        "total_pets": len(pets),
        "total_products": len(products)
    }
    
    return success_response(
        data=result,
        message="搜索成功"
    )
