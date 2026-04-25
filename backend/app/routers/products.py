from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from sqlalchemy.orm import joinedload

from app.database import get_db
from app.models import User, Product, Category
from app.schemas import ProductCreate, ProductUpdate, ProductResponse, ProductPublic
from app.routers.auth import get_current_user, get_current_active_admin

router = APIRouter(prefix="/products", tags=["商品"], redirect_slashes=False)


@router.get("", response_model=List[ProductPublic])
@router.get("/", response_model=List[ProductPublic])
def get_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    is_featured: Optional[int] = Query(None, ge=0, le=1),
    category_id: Optional[int] = Query(None, ge=1),
    is_active: Optional[int] = Query(None, ge=0, le=1),
    db: Session = Depends(get_db)
):
    query = db.query(Product).options(joinedload(Product.category))
    
    if is_featured is not None:
        query = query.filter(Product.is_featured == is_featured)
    
    if category_id is not None:
        query = query.filter(Product.category_id == category_id)
    
    if is_active is not None:
        query = query.filter(Product.is_active == is_active)
    
    products = query.order_by(desc(Product.created_at)).offset(skip).limit(limit).all()
    
    result = []
    for product in products:
        product_data = ProductPublic(
            id=product.id,
            name=product.name,
            image_url=product.image_url,
            description=product.description,
            price=product.price,
            original_price=product.original_price,
            stock=product.stock,
            category_id=product.category_id,
            category=product.category.name if product.category else None,
            category_name=product.category.name if product.category else None,
            is_featured=product.is_featured,
            is_active=product.is_active,
            sales_count=product.sales_count,
            created_at=product.created_at,
            updated_at=product.updated_at
        )
        result.append(product_data)
    
    return result


@router.get("/featured", response_model=List[ProductPublic])
def get_featured_products(
    limit: int = Query(3, ge=1, le=20),
    db: Session = Depends(get_db)
):
    products = db.query(Product).options(joinedload(Product.category)).filter(
        Product.is_active == 1
    ).order_by(desc(Product.is_featured), desc(Product.created_at)).limit(limit).all()
    
    result = []
    for product in products:
        product_data = ProductPublic(
            id=product.id,
            name=product.name,
            image_url=product.image_url,
            description=product.description,
            price=product.price,
            original_price=product.original_price,
            stock=product.stock,
            category_id=product.category_id,
            category=product.category.name if product.category else None,
            category_name=product.category.name if product.category else None,
            is_featured=product.is_featured,
            is_active=product.is_active,
            sales_count=product.sales_count,
            created_at=product.created_at,
            updated_at=product.updated_at
        )
        result.append(product_data)
    
    return result


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).options(joinedload(Product.category)).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="商品不存在"
        )
    if not product.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="商品不存在"
        )
    
    product_data = ProductResponse(
        id=product.id,
        name=product.name,
        image_url=product.image_url,
        description=product.description,
        price=product.price,
        original_price=product.original_price,
        stock=product.stock,
        category_id=product.category_id,
        category_name=product.category.name if product.category else None,
        is_featured=product.is_featured,
        is_active=product.is_active,
        sales_count=product.sales_count,
        created_at=product.created_at,
        updated_at=product.updated_at
    )
    return product_data


@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(
    product_data: ProductCreate,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    if product_data.category_id:
        category = db.query(Category).filter(Category.id == product_data.category_id).first()
        if not category:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"分类 ID '{product_data.category_id}' 不存在"
            )
    
    new_product = Product(
        name=product_data.name,
        image_url=product_data.image_url,
        description=product_data.description,
        price=product_data.price,
        original_price=product_data.original_price,
        stock=product_data.stock,
        category_id=product_data.category_id,
        is_featured=product_data.is_featured,
        is_active=product_data.is_active,
        sales_count=0
    )
    
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    
    db.refresh(new_product)
    product_with_category = db.query(Product).options(joinedload(Product.category)).filter(Product.id == new_product.id).first()
    
    result = ProductResponse(
        id=product_with_category.id,
        name=product_with_category.name,
        image_url=product_with_category.image_url,
        description=product_with_category.description,
        price=product_with_category.price,
        original_price=product_with_category.original_price,
        stock=product_with_category.stock,
        category_id=product_with_category.category_id,
        category_name=product_with_category.category.name if product_with_category.category else None,
        is_featured=product_with_category.is_featured,
        is_active=product_with_category.is_active,
        sales_count=product_with_category.sales_count,
        created_at=product_with_category.created_at,
        updated_at=product_with_category.updated_at
    )
    return result


@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product_data: ProductUpdate,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="商品不存在"
        )
    
    update_data = product_data.model_dump(exclude_unset=True)
    
    if 'category_id' in update_data and update_data['category_id']:
        category = db.query(Category).filter(Category.id == update_data['category_id']).first()
        if not category:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"分类 ID '{update_data['category_id']}' 不存在"
            )
    
    for key, value in update_data.items():
        setattr(product, key, value)
    
    db.commit()
    
    product_with_category = db.query(Product).options(joinedload(Product.category)).filter(Product.id == product.id).first()
    
    result = ProductResponse(
        id=product_with_category.id,
        name=product_with_category.name,
        image_url=product_with_category.image_url,
        description=product_with_category.description,
        price=product_with_category.price,
        original_price=product_with_category.original_price,
        stock=product_with_category.stock,
        category_id=product_with_category.category_id,
        category_name=product_with_category.category.name if product_with_category.category else None,
        is_featured=product_with_category.is_featured,
        is_active=product_with_category.is_active,
        sales_count=product_with_category.sales_count,
        created_at=product_with_category.created_at,
        updated_at=product_with_category.updated_at
    )
    return result


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: int,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="商品不存在"
        )
    
    db.delete(product)
    db.commit()


@router.post("/{product_id}/feature")
def toggle_featured(
    product_id: int,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="商品不存在"
        )
    
    product.is_featured = 1 if product.is_featured == 0 else 0
    db.commit()
    
    return {
        "is_featured": product.is_featured,
        "message": "成功更新精选状态"
    }


@router.post("/{product_id}/toggle")
def toggle_active(
    product_id: int,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="商品不存在"
        )
    
    product.is_active = 1 if product.is_active == 0 else 0
    db.commit()
    
    return {
        "is_active": product.is_active,
        "message": "成功更新上架状态"
    }
