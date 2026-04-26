from typing import Optional, List
from datetime import date
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.core import (
    success_response,
    pagination_response,
    get_current_user,
    get_current_active_admin,
    limiter,
    cache_manager,
    CACHE_KEY_FEATURED_PRODUCTS,
    CACHE_KEY_PRODUCTS_LIST,
    DEFAULT_CACHE_TTL
)
from app.services import product_service, category_service
from app.schemas.product import ProductCreate, ProductUpdate, ProductPublic, ProductResponse
from app.schemas.category import CategoryCreate, CategoryUpdate, CategoryResponse


router = APIRouter(prefix="/products", tags=["商品"])


@router.get("")
@router.get("/")
@limiter.limit("20/minute")
def get_products(
    request: Request,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    is_featured: Optional[int] = Query(None, ge=0, le=1),
    category_id: Optional[int] = Query(None, ge=1),
    is_active: Optional[int] = Query(1, ge=0, le=1),
    search: Optional[str] = Query(None, min_length=1),
    db: Session = Depends(get_db)
):
    cache_key = cache_manager.build_list_key(
        CACHE_KEY_PRODUCTS_LIST,
        skip=skip,
        limit=limit,
        is_featured=is_featured,
        category_id=category_id,
        is_active=is_active,
        search=search
    )
    
    cached_data = cache_manager.get(cache_key)
    if cached_data is not None:
        return cached_data
    
    products, total = product_service.get_products_with_count(
        db,
        skip=skip,
        limit=limit,
        is_featured=is_featured,
        category_id=category_id,
        is_active=is_active,
        search=search
    )
    
    result = pagination_response(
        data=[ProductPublic(
            id=p.id,
            name=p.name,
            image_url=p.image_url,
            images=p.images,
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
        ) for p in products],
        total=total,
        page=skip // limit + 1,
        page_size=limit
    )
    
    cache_manager.set(cache_key, result, DEFAULT_CACHE_TTL)
    return result


@router.get("/featured")
@limiter.limit("20/minute")
def get_featured_products(
    request: Request,
    limit: int = Query(3, ge=1, le=20),
    db: Session = Depends(get_db)
):
    cache_key = f"{CACHE_KEY_FEATURED_PRODUCTS}:limit={limit}"
    
    cached_data = cache_manager.get(cache_key)
    if cached_data is not None:
        return cached_data
    
    products = product_service.get_featured_products(db, limit=limit)
    
    result = success_response(
        data=[ProductPublic(
            id=p.id,
            name=p.name,
            image_url=p.image_url,
            images=p.images,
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
        ) for p in products],
        message="获取精选商品成功"
    )
    
    cache_manager.set(cache_key, result, DEFAULT_CACHE_TTL)
    return result


@router.get("/{product_id}")
@limiter.limit("20/minute")
def get_product(
    request: Request,
    product_id: int,
    db: Session = Depends(get_db)
):
    product = product_service.get_active_by_id(db, product_id)
    
    return success_response(
        data=ProductResponse(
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
        ),
        message="获取商品详情成功"
    )


@router.post("", status_code=201)
@router.post("/", status_code=201)
@limiter.limit("20/minute")
def create_product(
    request: Request,
    product_data: ProductCreate,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    product = product_service.create_product(db, product_data)
    
    cache_manager.delete_products_cache()
    
    return success_response(
        data=ProductResponse(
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
        ),
        message="创建商品成功",
        status_code=201
    )


@router.put("/{product_id}")
@limiter.limit("20/minute")
def update_product(
    request: Request,
    product_id: int,
    product_data: ProductUpdate,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    product = product_service.update_product(db, product_id, product_data)
    
    cache_manager.delete_products_cache()
    
    return success_response(
        data=ProductResponse(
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
        ),
        message="更新商品成功"
    )


@router.delete("/{product_id}", status_code=204)
@limiter.limit("20/minute")
def delete_product(
    request: Request,
    product_id: int,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    product_service.delete_product(db, product_id)
    
    cache_manager.delete_products_cache()
    
    return success_response(
        message="删除商品成功",
        status_code=204
    )


@router.post("/{product_id}/feature")
@limiter.limit("20/minute")
def toggle_featured(
    request: Request,
    product_id: int,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    result = product_service.toggle_featured(db, product_id)
    
    cache_manager.delete_products_cache()
    
    return success_response(
        data=result,
        message="成功更新精选状态"
    )


@router.post("/{product_id}/toggle")
@limiter.limit("20/minute")
def toggle_active(
    request: Request,
    product_id: int,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    result = product_service.toggle_active(db, product_id)
    
    cache_manager.delete_products_cache()
    
    return success_response(
        data=result,
        message="成功更新上架状态"
    )


router_categories = APIRouter(prefix="/categories", tags=["分类"])


@router_categories.get("")
@router_categories.get("/")
@limiter.limit("20/minute")
def get_categories(
    request: Request,
    db: Session = Depends(get_db)
):
    categories = category_service.get_all(db)
    
    return success_response(
        data=[CategoryResponse.model_validate(c) for c in categories],
        message="获取分类列表成功"
    )


@router_categories.get("/{category_id}")
@limiter.limit("20/minute")
def get_category(
    request: Request,
    category_id: int,
    db: Session = Depends(get_db)
):
    category = category_service.get_by_id(db, category_id)
    
    return success_response(
        data=CategoryResponse.model_validate(category),
        message="获取分类详情成功"
    )


@router_categories.post("", status_code=201)
@router_categories.post("/", status_code=201)
@limiter.limit("20/minute")
def create_category(
    request: Request,
    category_data: CategoryCreate,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    category = category_service.create_category(db, category_data)
    
    cache_manager.delete_products_cache()
    
    return success_response(
        data=CategoryResponse.model_validate(category),
        message="创建分类成功",
        status_code=201
    )


@router_categories.put("/{category_id}")
@limiter.limit("20/minute")
def update_category(
    request: Request,
    category_id: int,
    category_data: CategoryUpdate,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    category = category_service.update_category(db, category_id, category_data)
    
    cache_manager.delete_products_cache()
    
    return success_response(
        data=CategoryResponse.model_validate(category),
        message="更新分类成功"
    )


@router_categories.delete("/{category_id}", status_code=204)
@limiter.limit("20/minute")
def delete_category(
    request: Request,
    category_id: int,
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    category_service.delete_category(db, category_id)
    
    cache_manager.delete_products_cache()
    
    return success_response(
        message="删除分类成功",
        status_code=204
    )
