from sqlalchemy.orm import Session
from fastapi import HTTPException, status, Response
from sqlalchemy.exc import SQLAlchemyError
from ..models import order_details as model
from ..models import menu as menu_model


def create(db: Session, request):
    # Fetch the menu item to get the current price
    menu_item = db.query(menu_model.Menu).filter(
        menu_model.Menu.menu_id == request.menu_item_id
    ).first()

    if not menu_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Menu item {request.menu_item_id} not found"
        )

    # Calculate totals
    unit_price = menu_item.price
    line_total = unit_price * request.quantity

    new_item = model.OrderDetail(
        order_id=request.order_id,
        menu_item_id=request.menu_item_id,
        quantity=request.quantity,
        unit_price=menu_item.price,
        line_total=line_total
    )

    try:
        db.add(new_item)
        db.commit()
        db.refresh(new_item)
    except SQLAlchemyError as e:
        db.rollback()
        error = str(e.__dict__.get('orig', e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)

    return new_item


def read_all(db: Session):
    try:
        return db.query(model.OrderDetail).all()
    except SQLAlchemyError as e:
        error = str(e.__dict__.get('orig', e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)


def read_one(db: Session, order_id):
    try:
        item = db.query(model.OrderDetail).filter(model.OrderDetail.order_item_id == order_id).first()
        if not item:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order Detail not found!")
        return item
    except SQLAlchemyError as e:
        error = str(e.__dict__.get('orig', e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)


def update(db: Session, order_id, request):
    try:
        item_query = db.query(model.OrderDetail).filter(model.OrderDetail.order_item_id == order_id)
        existing_item = item_query.first()
        if not item_query.first():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order Detail not found!")

        update_data = request.model_dump(exclude_unset=True)

        # Recalculate the line_total
        if 'quantity' in update_data:
            new_quantity = update_data['quantity']
            new_total = existing_item.unit_price * new_quantity
            update_data['line_total'] = new_total

        item_query.update(update_data, synchronize_session=False)
        db.commit()
        return item_query.first()
    except SQLAlchemyError as e:
        db.rollback()
        error = str(e.__dict__.get('orig', e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)


def delete(db: Session, order_id):
    try:
        item_query = db.query(model.OrderDetail).filter(model.OrderDetail.order_item_id == order_id)
        if not item_query.first():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order Detail not found!")

        item_query.delete(synchronize_session=False)
        db.commit()
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except SQLAlchemyError as e:
        db.rollback()
        error = str(e.__dict__.get('orig', e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)