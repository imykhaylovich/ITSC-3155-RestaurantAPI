from sqlalchemy.orm import Session
from fastapi import HTTPException, status, Response, Depends
from sqlalchemy.exc import SQLAlchemyError
from decimal import Decimal
from datetime import datetime, timezone
import uuid

from ..models import orders as model
from ..models import customer as customer_model
from ..models import order_details as order_detail_model
from ..models import menu as menu_model
from ..models import promotions as promotion_model
from ..models import payment as payment_model
from ..models import recipes as recipe_model
from ..schemas.orders import OrderCreate, OrderUpdate

def check_inventory(db: Session, menu_item_id: int, quantity: int):
    """
    Checks if there are enough resources for a given menu item quantity.
    Returns True if stock is sufficient, raises HTTPException otherwise.
    """
    # 1. Check if the menu item has any recipe defined (Menu Validity Check)
    recipes = db.query(recipe_model.Recipe).filter(
        recipe_model.Recipe.menu_id == menu_item_id
    ).all()

    if not recipes:
        menu_item = db.query(menu_model.Menu).filter(menu_model.Menu.menu_id == menu_item_id).first()
        item_name = menu_item.name if menu_item else f"ID {menu_item_id}"
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Menu item '{item_name}' cannot be ordered: Missing recipe details."
        )

    # 2. Check resources for each recipe ingredient
    insufficient_resources = []
    
    for recipe_item in recipes:
        needed_quantity = recipe_item.amount * quantity
        resource = recipe_item.resource # Access Resource object via relationship

        if resource.resource_quantity < needed_quantity:
            insufficient_resources.append(
                f"{resource.name} (Need: {needed_quantity} {recipe_item.unit}, Stock: {resource.resource_quantity} {resource.default_unit})"
            )

    if insufficient_resources:
        menu_item = db.query(menu_model.Menu).filter(menu_model.Menu.menu_id == menu_item_id).first()
        item_name = menu_item.name if menu_item else f"ID {menu_item_id}"
        
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Menu item '{item_name}' cannot be ordered due to insufficient stock for: {'; '.join(insufficient_resources)}"
        )
    
    return True # Inventory is sufficient

def create(db: Session, request: OrderCreate):
    """
    Creates a new order for a guest customer.
    This function will:
    1. Find or Create the Customer.
    2. Get Menu item prices, calculate totals, and deduct from inventory.
    3. Create the Order and associated OrderDetails.
    """
    try:
        # Store the Customer object if their email exists in the DB.
        existing_customer = db.query(customer_model.Customer).filter(
            customer_model.Customer.email == request.customer_details.email
        ).first()

        if existing_customer:
            customer_id_for_order = existing_customer.customer_id

            # Update info if they passed different values.
            existing_customer.name = request.customer_details.name
            existing_customer.phone = request.customer_details.phone
            existing_customer.address = request.customer_details.address
            db.add(existing_customer)
        else:
            # Customer does not exist. Create a new one.
            new_customer = customer_model.Customer(
                **request.customer_details.model_dump()
            )
            db.add(new_customer)
            db.flush()
            customer_id_for_order = new_customer.customer_id

        # 2. Process items, calculate totals, and deduct inventory
        subtotal = Decimal('0.00')
        order_details_list = []

        for item in request.items:
            #check is recipe exists for the menu item
            menu_item = db.query(menu_model.Menu).filter(
                menu_model.Menu.menu_id == item.menu_item_id
            ).first()
            #Get the menu item from DB to find its price and recipe
            menu_item = db.query(menu_model.Menu).filter(
                menu_model.Menu.menu_id == item.menu_item_id
            ).first()

            if not menu_item:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Menu item with id {item.menu_item_id} not found."
                )
            
            check_inventory(db, menu_item.menu_id, item.quantity)
            for recipe_item in menu_item.recipes:
                needed_quantity = recipe_item.amount * item.quantity

            # Deduct inventory
            for recipe_item in menu_item.recipes:
                needed_quantity = recipe_item.amount * item.quantity

                # Deduct inventory
                if recipe_item.resource:
                    recipe_item.resource.resource_quantity -= needed_quantity
                    db.add(recipe_item.resource)

            # Calculate line total and add to subtotal
            unit_price = menu_item.price
            line_total = unit_price * item.quantity
            subtotal += line_total

            # Create the OrderDetail DB model
            new_detail = order_detail_model.OrderDetail(
                menu_item_id=item.menu_item_id,
                quantity=item.quantity,
                unit_price=unit_price,
                line_total=line_total
            )
            order_details_list.append(new_detail)

        # Calculate final totals
        discount=Decimal("0.00")
        if request.promotion_code:
            promo=(
            db.query(promotion_model.Promotion)
            .filter(promotion_model.Promotion.promotion_code == request.promotion_code)
            .first()
            )
            if not promo:
                raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Promotion code not found."
                )
            if promo.discount_type=="percent":
                discount=subtotal*(promo.discount_value/Decimal("100"))
            else:
                discount=promo.discount_value

        tax = subtotal * Decimal('0.07')
        total_price = subtotal + tax-discount

        # 3. Update order status
        initial_status = request.status
        if request.payment_info:
            initial_status= "completed"

        # 4. Generate tracking number
        tracking_number = str(uuid.uuid4())

        # 5. Create the order
        new_order = model.Order(
            customer_id=customer_id_for_order,
            promotion_code=request.promotion_code,
            status=initial_status,
            order_type=request.order_type,
            subtotal=subtotal,
            tax=tax,
            total_price=total_price,
            tracking_number=tracking_number,
        )

        # Link the details to the order
        new_order.order_details = order_details_list

        db.add(new_order)

        db.flush()

        if request.payment_info:
            new_payment=payment_model.Payment(
                order_id=new_order.order_id,
                card_last4=request.payment_info.card_number[-4:],
                amount=total_price,
                transaction_status="success"
            )
            db.add(new_payment)

        # Commit the transaction (customer, inventory, order, and details)
        db.commit()
        db.refresh(new_order)
        return new_order

    except HTTPException as e:
        db.rollback()
        raise e
    except SQLAlchemyError as e:
        db.rollback()
        error = str(e.__dict__.get('orig', e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )
    
def read_by_date_range(db: Session, start_date: datetime, end_date: datetime):
    """
    Reads orders that fall within a specified date range (inclusive).
    """
    try:
        # Use SQLAlchemy's between() function for date range filtering
        # Note: We use the datetime objects directly. SQLAlchemy handles the SQL conversion.
        result = (
            db.query(model.Order)
            .filter(model.Order.order_date.between(start_date, end_date))
            .all()
        )
        return result
    except SQLAlchemyError as e:
        error = str(e.__dict__.get('orig', e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)

def read_all(db: Session):
    try:
        result = db.query(model.Order).all()
        return result
    except SQLAlchemyError as e:
        error = str(e.__dict__.get('orig', e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)


def read_one(db: Session, order_id: int):
    try:
        item = db.query(model.Order).filter(model.Order.order_id == order_id).first()
        if not item:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found!")
        return item
    except SQLAlchemyError as e:
        error = str(e.__dict__.get('orig', e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)

def read_by_tracking_number(db:Session,tracking_number:str):
    try:
        order=(
            db.query(model.Order)
            .filter(model.Order.tracking_number==tracking_number)
            .first()
        )
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order with this tracking number not found."
            )
        if order.status=="cancelled":
            return{
                "tracking_number": order.tracking_number,
                "status":"cancelled",
                "message":"Your Order was cancelled.",
                "eta_minutes":None,
            }
        now=datetime.now(timezone.utc)
        time= (now - order.order_date).total_seconds() / 60.0
        if time<5:
            status_label="pending"
            message="We got your order and will start preparing it soon."
            eta_minutes="15-20 minutes"
        elif time<12:
            status_label="preparing"
            message="Your order is being prepared."
            eta_minutes="5-10 minutes"
        else:
            status_label="ready"
            message="Your order is ready."
            eta_minutes="0"
        return {
            "tracking_number":order.tracking_number,
            "status": status_label,
            "message":message,
            "eta_minutes":eta_minutes,

        }

    except SQLAlchemyError as e:
        error = str(e.__dict__.get('orig', e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)



def update(db: Session, order_id: int, request: OrderUpdate):
    try:
        item_query = db.query(model.Order).filter(model.Order.order_id == order_id)
        existing_item = item_query.first()

        if not existing_item:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found!")

        update_data = request.model_dump(exclude_unset=True)

        item_query.update(update_data, synchronize_session=False)
        db.commit()
        db.refresh(existing_item)
        return existing_item

    except SQLAlchemyError as e:
        db.rollback()
        error = str(e.__dict__.get('orig', e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)


def delete(db: Session, order_id: int):
    try:
        item_query = db.query(model.Order).filter(model.Order.order_id == order_id)
        existing_item = item_query.first()

        if not existing_item:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found!")

        item_query.delete(synchronize_session=False)
        db.commit()
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    except SQLAlchemyError as e:
        db.rollback()
        error = str(e.__dict__.get('orig', e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)