from models import Base, User, Flight, Booking
from db import engine, SessionLocal
from datetime import datetime, timedelta
import random

def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    # Clear existing data
    db.query(Booking).delete()
    db.query(User).delete()
    db.query(Flight).delete()
    db.commit()
    # Add demo users
    users = [
        User(name="Alice", email="alice@example.com"),
        User(name="Bob", email="bob@example.com"),
        User(name="Charlie", email="charlie@galaxium.com"),
        User(name="Diana", email="diana@moonmail.com"),
        User(name="Eve", email="eve@marsmail.com"),
        User(name="Frank", email="frank@venusmail.com"),
        User(name="Grace", email="grace@jupiter.com"),
        User(name="Heidi", email="heidi@europa.com"),
        User(name="Ivan", email="ivan@asteroidbelt.com"),
        User(name="Judy", email="judy@pluto.com"),
    ]
    db.add_all(users)
    db.commit()
    # Add demo flights (seat tuples: economy, business, galaxium; roughly 70% / 20% / 10%)
    flight_data = [
        ("Earth", "Mars", "2099-01-01T09:00:00Z", "2099-01-01T17:00:00Z", 1000000, (14, 4, 2)),
        ("Earth", "Moon", "2099-01-02T10:00:00Z", "2099-01-02T14:00:00Z", 500000, (7, 2, 1)),
        ("Mars", "Earth", "2099-01-03T12:00:00Z", "2099-01-03T20:00:00Z", 950000, (14, 4, 2)),
        ("Venus", "Earth", "2099-01-04T08:00:00Z", "2099-01-04T18:00:00Z", 1200000, (7, 2, 1)),
        ("Jupiter", "Europa", "2099-01-05T15:00:00Z", "2099-01-05T19:00:00Z", 2000000, (3, 1, 1)),
        ("Earth", "Venus", "2099-01-06T07:00:00Z", "2099-01-06T15:00:00Z", 1100000, (10, 3, 1)),
        ("Moon", "Mars", "2099-01-07T11:00:00Z", "2099-01-07T19:00:00Z", 800000, (14, 4, 2)),
        ("Mars", "Jupiter", "2099-01-08T13:00:00Z", "2099-01-08T23:00:00Z", 2500000, (7, 2, 1)),
        ("Europa", "Earth", "2099-01-09T09:00:00Z", "2099-01-09T21:00:00Z", 3000000, (7, 2, 1)),
        ("Earth", "Pluto", "2099-01-10T06:00:00Z", "2099-01-11T06:00:00Z", 5000000, (3, 1, 1)),
    ]
    flights = [
        Flight(
            origin=origin, destination=destination, departure_time=departure, arrival_time=arrival, price=price,
            seats_economy_available=economy, seats_business_available=business, seats_galaxium_available=galaxium,
            seats_available=economy + business + galaxium,
        )
        for origin, destination, departure, arrival, price, (economy, business, galaxium) in flight_data
    ]
    db.add_all(flights)
    db.commit()
    # Add demo bookings
    user_ids = [user.user_id for user in db.query(User).all()]
    all_flights = db.query(Flight).all()
    statuses = ["booked", "cancelled", "completed"]
    seat_classes = ["economy", "business", "galaxium"]
    price_multipliers = {"economy": 1, "business": 1.5, "galaxium": 2.5}
    bookings = []
    now = datetime.utcnow()
    for i in range(20):
        user_id = random.choice(user_ids)
        flight = random.choice(all_flights)
        status = random.choice(statuses)
        seat_class = random.choice(seat_classes)
        if status == "booked":
            # Active bookings occupy a seat, so pick a class that still has capacity
            available = [c for c in seat_classes if getattr(flight, f"seats_{c}_available") > 0]
            if not available:
                status = "cancelled"
            else:
                seat_class = random.choice(available)
                setattr(flight, f"seats_{seat_class}_available", getattr(flight, f"seats_{seat_class}_available") - 1)
                flight.seats_available -= 1
        booking_time = (now - timedelta(days=random.randint(0, 30), hours=random.randint(0, 23))).isoformat() + "Z"
        bookings.append(Booking(
            user_id=user_id, flight_id=flight.flight_id, status=status, booking_time=booking_time,
            seat_class=seat_class, price_paid=round(flight.price * price_multipliers[seat_class]),
        ))
    db.add_all(bookings)
    db.commit()
    db.close()
    print("Database seeded with elaborate demo data!")

if __name__ == "__main__":
    seed() 