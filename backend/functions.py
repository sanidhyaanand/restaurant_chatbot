# functions.py - Business Logic for Restaurant Reservations

from sqlalchemy.orm import Session
from sqlalchemy import and_
from datetime import datetime, timedelta
from random import random   

from .database import SessionLocal
from .models import User, Restaurant, Table, Reservation

# Function to get restaurants based on filters
def get_restaurants(name=None, location=None, capacity=None, price=None, restaurant_type=None, cuisine=None):
    session = SessionLocal()
    try:
        query = session.query(Restaurant)
        if name:
            query = query.filter(Restaurant.name == name)
        if location:
            query = query.filter(Restaurant.location == location)
        if capacity:
            query = query.filter(Restaurant.capacity >= capacity)
        if price:
            if isinstance(price, list):
                query = query.filter(Restaurant.price.in_(price))
            else:
                query = query.filter(Restaurant.price == price)
        if restaurant_type:
            query = query.filter(Restaurant.restaurant_type == restaurant_type)
        if cuisine:
            query = query.filter(Restaurant.cuisine == cuisine)
        return [
            {
                "id": r.id, "name": r.name, "location": r.location, "price": r.price,
                "type": r.restaurant_type, "cuisine": r.cuisine
            }
            for r in query.all()
        ]
    finally:
        session.close()

# Function to check table availability
def get_availability(restaurant_name, num_seats, date, time):
    session = SessionLocal()
    try:
        datetime_obj = datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M")
        restaurant = session.query(Restaurant).filter(Restaurant.name == restaurant_name).first()
        if not restaurant:
            return None
        possible_tables = session.query(Table).filter(
            Table.restaurant_id == restaurant.id,
            Table.seats >= num_seats
        ).all()
        for table in possible_tables:
            overlapping_reservations = session.query(Reservation).filter(
                Reservation.table_id == table.id,
                and_(
                    datetime_obj >= Reservation.reservation_start_time - timedelta(minutes=90),
                    datetime_obj <= Reservation.reservation_end_time + timedelta(minutes=90)
                )
            ).count()
            if overlapping_reservations == 0:
                return {"available_table_id": table.id}
        return None
    finally:
        session.close()

# Function to create a reservation
def create_reservation(email, restaurant_name, num_seats, date, time):
    session = SessionLocal()
    print(session)
    try:
        if not email:
            return "Email not provided, please enter your details"
        user = session.query(User).filter(User.email == email).first()
        if not user:
            user = User(
                email=email,
                name=random(),
                phone=random()
            )
            session.add(user)
            session.flush()  # Ensures the object is assigned an ID before commit
            session.commit()
            session.refresh(user)  # Ensure latest state

        availability = get_availability(restaurant_name, num_seats, date, time)
        if not availability:
            return "No tables available"
        reservation = Reservation(
            user_id=user.id,
            restaurant_id=session.query(Restaurant).filter(Restaurant.name == restaurant_name).first().id,
            table_id=availability["available_table_id"],
            reservation_start_time=datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M"),
            reservation_end_time=datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M") + timedelta(minutes=90)
        )
        session.add(reservation)
        session.flush()  # Ensures the object is assigned an ID before commit
        session.commit()
        session.refresh(reservation)  # Ensure latest state
        return "Reservation successful"
    finally:
        session.close()

# Function to cancel a reservation
def cancel_reservation(email=None, date=None, restaurant_name=None):
    session = SessionLocal()
    try:
        if not email:
            return "Email not provided, please enter your details"
        user = session.query(User).filter(User.email == email).first()
        if not user:
            return "Invalid details entered"

        if (not date) or (not restaurant_name):
            return "INCOMPLETE DATA"
            
        query = session.query(Reservation).filter(Reservation.user_id == user.id)
        if restaurant_name:
            restaurant = session.query(Restaurant).filter(Restaurant.name == restaurant_name).first()
            if restaurant:
                query = query.filter(Reservation.restaurant_id == restaurant.id)
        if date:
            datetime_obj = datetime.strptime(date, "%Y-%m-%d")
            query = query.filter(Reservation.reservation_start_time >= datetime_obj, Reservation.reservation_start_time < datetime_obj + timedelta(days=1))
        reservations = query.all()
                      
        if not reservations:
            return "No reservations found"
        
        for res in reservations:
            session.delete(res)
        session.flush()  # Ensures the object is assigned an ID before commit
        session.commit() # Ensure latest state
        return "Reservation(s) canceled successfully"
    finally:
        session.close()

# def create_user(email, name, phone):
#     session = SessionLocal()
#     try:
#         user = session.query(User).filter(User.email == email).first()
#         if user:
#             return "User already exists"

#         user = User(
#             name=name,
#             phone=phone,
#             email=email,
#         )
#         session.add(user)
#         session.flush()  # Ensures the object is assigned an ID before commit
#         session.commit()
#         session.refresh(user)  # Ensure latest state

#         return "User registration successful"
#     finally:
#         session.close()