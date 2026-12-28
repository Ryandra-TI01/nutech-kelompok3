import logging

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.models import Order, OrderItem, Product
from app.schemas import OrderCreate, ProductCreate, ProductUpdate

logger = logging.getLogger("nutech.services")


def list_products(
    db: Session,
    category: str | None = None,
    search: str | None = None,
) -> list[Product]:
    """List products with optional category and case-insensitive name search."""
    stmt = select(Product).order_by(Product.id.asc())
    if category and category.strip():
        stmt = stmt.where(Product.category.ilike(category.strip()))
    if search and search.strip():
        pattern = f"%{search.strip()}%"
        stmt = stmt.where(Product.name.ilike(pattern))
    return list(db.scalars(stmt).all())


def create_product(db: Session, payload: ProductCreate) -> Product:
    """Persist a new product in the catalog."""
    product = Product(
        name=payload.name.strip(),
        description=payload.description.strip(),
        category=payload.category.strip(),
        price=round(payload.price, 2),
        stock=payload.stock,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    logger.info("Created product id=%s name=%s", product.id, product.name)
    return product


def get_product(db: Session, product_id: int) -> Product:
    """Fetch a single product by ID or raise LookupError."""
    product = db.get(Product, product_id)
    if product is None:
        raise LookupError(f"Product {product_id} not found")
    return product


def update_product(db: Session, product_id: int, payload: ProductUpdate) -> Product:
    """Partially update an existing product."""
    product = get_product(db, product_id)
    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        raise ValueError("At least one field must be provided for update")

    for field, value in updates.items():
        if value is None:
            raise ValueError(f"Field '{field}' cannot be null")
        if isinstance(value, str):
            value = value.strip()
            if field in {"name", "category"} and not value:
                raise ValueError(f"Field '{field}' cannot be blank")
        if field == "price":
            value = round(value, 2)
        setattr(product, field, value)

    db.commit()
    db.refresh(product)
    logger.info("Updated product id=%s", product.id)
    return product


def delete_product(db: Session, product_id: int) -> None:
    """Delete a product by ID, failing if referenced by existing orders."""
    product = get_product(db, product_id)
    try:
        db.delete(product)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ValueError("Cannot delete product referenced by existing orders") from exc
    logger.info("Deleted product id=%s", product_id)


def create_order(db: Session, payload: OrderCreate) -> Order:
    """Create an order atomically while verifying product existence and stock."""
    if not payload.items:
        raise ValueError("Order must contain at least one item")

    order_items: list[OrderItem] = []
    total_amount = 0.0

    try:
        for item in payload.items:
            stmt = select(Product).where(Product.id == item.product_id)
            if db.get_bind().dialect.name != "sqlite":
                stmt = stmt.with_for_update()
            product = db.scalar(stmt)
            if product is None:
                raise LookupError(f"Product {item.product_id} not found")
            if product.stock < item.quantity:
                raise ValueError(
                    f"Insufficient stock for product {product.id}: "
                    f"available {product.stock}, requested {item.quantity}"
                )

            product.stock -= item.quantity
            line_total = product.price * item.quantity
            total_amount += line_total
            order_items.append(
                OrderItem(
                    product_id=product.id,
                    quantity=item.quantity,
                    unit_price=product.price,
                )
            )

        order = Order(
            customer_name=payload.customer_name.strip(),
            customer_email=payload.customer_email.strip().lower(),
            status="confirmed",
            total_amount=round(total_amount, 2),
            items=order_items,
        )
        db.add(order)
        db.commit()
        logger.info("Created order id=%s total=%.2f", order.id, order.total_amount)
        return get_order(db, order.id)
    except Exception:
        db.rollback()
        raise


def list_orders(db: Session) -> list[Order]:
    """List all orders with their line items."""
    stmt = select(Order).options(selectinload(Order.items)).order_by(Order.id.desc())
    return list(db.scalars(stmt).all())


def get_order(db: Session, order_id: int) -> Order:
    """Fetch a single order with its line items or raise LookupError."""
    stmt = select(Order).options(selectinload(Order.items)).where(Order.id == order_id)
    order = db.scalar(stmt)
    if order is None:
        raise LookupError(f"Order {order_id} not found")
    return order
