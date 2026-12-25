import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from models import User, Flight, Booking
from schemas import ErrorResponse
from services import flight, user, booking


class TestFlightService:
    """Test flight service functions."""

    def test_list_flights_empty(self, db_session):
        """Test listing flights when database is empty."""
        result = flight.list_flights(db_session)
        assert result == []

    def test_list_flights_with_data(self, db_session):
        """Test listing flights with data in database."""
        db_session.add(Flight(
            origin="Earth",
            destination="Mars",
            departure_time="2099-01-01T09:00:00Z",
            arrival_time="2099-01-01T17:00:00Z",
            price=1000000,
            seats_available=5, seats_economy_available=3, seats_business_available=1, seats_galaxium_available=1
        ))
        db_session.commit()

        result = flight.list_flights(db_session)
        assert len(result) == 1
        assert result[0].origin == "Earth"
        assert result[0].destination == "Mars"


class TestUserService:
    """Test user service functions."""

    def test_register_user_success(self, db_session):
        """Test successful user registration."""
        result = user.register_user(db_session, "Test User", "test@example.com")
        assert result.name == "Test User"
        assert result.email == "test@example.com"
        assert result.user_id > 0

    def test_register_user_duplicate_email(self, db_session):
        """Test registration with duplicate email."""
        user.register_user(db_session, "User 1", "test@example.com")
        result = user.register_user(db_session, "User 2", "test@example.com")

        assert isinstance(result, ErrorResponse)
        assert result.error_code == "EMAIL_EXISTS"

    def test_get_user_success(self, db_session):
        """Test successful user retrieval."""
        db_session.add(User(name="Test User", email="test@example.com"))
        db_session.commit()

        result = user.get_user(db_session, "Test User", "test@example.com")
        assert result.name == "Test User"
        assert result.email == "test@example.com"

    def test_get_user_not_found(self, db_session):
        """Test user retrieval when not found."""
        result = user.get_user(db_session, "NonExistent", "none@example.com")
        assert isinstance(result, ErrorResponse)
        assert result.error_code == "USER_NOT_FOUND"


class TestBookingService:
    """Test booking service functions."""

    def test_book_flight_success(self, db_session):
        """Test successful flight booking."""
        db_session.add(User(name="Test User", email="test@example.com"))
        db_session.add(Flight(
            origin="Earth",
            destination="Mars",
            departure_time="2099-01-01T09:00:00Z",
            arrival_time="2099-01-01T17:00:00Z",
            price=1000000,
            seats_available=5, seats_economy_available=3, seats_business_available=1, seats_galaxium_available=1
        ))
        db_session.commit()

        user_obj = db_session.query(User).first()
        flight_obj = db_session.query(Flight).first()

        result = booking.book_flight(db_session, user_obj.user_id, "Test User", flight_obj.flight_id)
        assert result.status == "booked"
        assert result.user_id == user_obj.user_id
        assert result.flight_id == flight_obj.flight_id

        # Verify seat was decremented
        db_session.refresh(flight_obj)
        assert flight_obj.seats_available == 4

    def test_book_flight_not_found(self, db_session):
        """Test booking non-existent flight."""
        db_session.add(User(name="Test User", email="test@example.com"))
        db_session.commit()
        user_obj = db_session.query(User).first()

        result = booking.book_flight(db_session, user_obj.user_id, "Test User", 999)
        assert isinstance(result, ErrorResponse)
        assert result.error_code == "FLIGHT_NOT_FOUND"

    def test_book_flight_no_seats(self, db_session):
        """Test booking when no seats available."""
        db_session.add(User(name="Test User", email="test@example.com"))
        db_session.add(Flight(
            origin="Earth",
            destination="Mars",
            departure_time="2099-01-01T09:00:00Z",
            arrival_time="2099-01-01T17:00:00Z",
            price=1000000,
            seats_available=0, seats_economy_available=0, seats_business_available=0, seats_galaxium_available=0
        ))
        db_session.commit()

        user_obj = db_session.query(User).first()
        flight_obj = db_session.query(Flight).first()

        result = booking.book_flight(db_session, user_obj.user_id, "Test User", flight_obj.flight_id)
        assert isinstance(result, ErrorResponse)
        assert result.error_code == "NO_SEATS_AVAILABLE"

    def test_book_flight_user_not_found(self, db_session):
        """Test booking with non-existent user."""
        db_session.add(Flight(
            origin="Earth",
            destination="Mars",
            departure_time="2099-01-01T09:00:00Z",
            arrival_time="2099-01-01T17:00:00Z",
            price=1000000,
            seats_available=5, seats_economy_available=3, seats_business_available=1, seats_galaxium_available=1
        ))
        db_session.commit()
        flight_obj = db_session.query(Flight).first()

        result = booking.book_flight(db_session, 999, "Fake User", flight_obj.flight_id)
        assert isinstance(result, ErrorResponse)
        assert result.error_code == "USER_NOT_FOUND"

    def test_book_flight_name_mismatch(self, db_session):
        """Test booking with wrong name for user ID."""
        db_session.add(User(name="Real Name", email="test@example.com"))
        db_session.add(Flight(
            origin="Earth",
            destination="Mars",
            departure_time="2099-01-01T09:00:00Z",
            arrival_time="2099-01-01T17:00:00Z",
            price=1000000,
            seats_available=5, seats_economy_available=3, seats_business_available=1, seats_galaxium_available=1
        ))
        db_session.commit()

        user_obj = db_session.query(User).first()
        flight_obj = db_session.query(Flight).first()

        result = booking.book_flight(db_session, user_obj.user_id, "Wrong Name", flight_obj.flight_id)
        assert isinstance(result, ErrorResponse)
        assert result.error_code == "NAME_MISMATCH"

    def test_cancel_booking_success(self, db_session):
        """Test successful booking cancellation."""
        db_session.add(User(name="Test User", email="test@example.com"))
        db_session.add(Flight(
            origin="Earth",
            destination="Mars",
            departure_time="2099-01-01T09:00:00Z",
            arrival_time="2099-01-01T17:00:00Z",
            price=1000000,
            seats_available=4, seats_economy_available=2, seats_business_available=1, seats_galaxium_available=1
        ))
        db_session.commit()

        user_obj = db_session.query(User).first()
        flight_obj = db_session.query(Flight).first()

        db_session.add(Booking(
            user_id=user_obj.user_id,
            flight_id=flight_obj.flight_id,
            status="booked",
            booking_time="2099-01-01T10:00:00Z"
        ))
        db_session.commit()

        booking_obj = db_session.query(Booking).first()
        result = booking.cancel_booking(db_session, booking_obj.booking_id)

        assert result.status == "cancelled"

        # Verify seat was restored
        db_session.refresh(flight_obj)
        assert flight_obj.seats_available == 5

    def test_cancel_booking_not_found(self, db_session):
        """Test cancelling non-existent booking."""
        result = booking.cancel_booking(db_session, 999)
        assert isinstance(result, ErrorResponse)
        assert result.error_code == "BOOKING_NOT_FOUND"

    def test_cancel_booking_already_cancelled(self, db_session):
        """Test cancelling already cancelled booking."""
        db_session.add(User(name="Test User", email="test@example.com"))
        db_session.add(Flight(
            origin="Earth",
            destination="Mars",
            departure_time="2099-01-01T09:00:00Z",
            arrival_time="2099-01-01T17:00:00Z",
            price=1000000,
            seats_available=5, seats_economy_available=3, seats_business_available=1, seats_galaxium_available=1
        ))
        db_session.commit()

        user_obj = db_session.query(User).first()
        flight_obj = db_session.query(Flight).first()

        db_session.add(Booking(
            user_id=user_obj.user_id,
            flight_id=flight_obj.flight_id,
            status="cancelled",
            booking_time="2099-01-01T10:00:00Z"
        ))
        db_session.commit()

        booking_obj = db_session.query(Booking).first()
        result = booking.cancel_booking(db_session, booking_obj.booking_id)

        assert isinstance(result, ErrorResponse)
        assert result.error_code == "ALREADY_CANCELLED"

    def test_get_bookings_success(self, db_session):
        """Test getting user bookings."""
        db_session.add(User(name="Test User", email="test@example.com"))
        db_session.add(Flight(
            origin="Earth",
            destination="Mars",
            departure_time="2099-01-01T09:00:00Z",
            arrival_time="2099-01-01T17:00:00Z",
            price=1000000,
            seats_available=5, seats_economy_available=3, seats_business_available=1, seats_galaxium_available=1
        ))
        db_session.commit()

        user_obj = db_session.query(User).first()
        flight_obj = db_session.query(Flight).first()

        db_session.add(Booking(
            user_id=user_obj.user_id,
            flight_id=flight_obj.flight_id,
            status="booked",
            booking_time="2099-01-01T10:00:00Z"
        ))
        db_session.commit()

        result = booking.get_bookings(db_session, user_obj.user_id)
        assert len(result) == 1
        assert result[0].status == "booked"

    def test_get_bookings_empty(self, db_session):
        """Test getting bookings when user has none."""
        result = booking.get_bookings(db_session, 999)
        assert result == []


class TestSeatClasses:
    """Test seat class behavior in booking service functions."""

    PRICE = 1000000

    def _setup(self, db_session, economy=3, business=2, galaxium=1):
        db_session.add(User(name="Test User", email="test@example.com"))
        db_session.add(Flight(
            origin="Earth",
            destination="Mars",
            departure_time="2099-01-01T09:00:00Z",
            arrival_time="2099-01-01T17:00:00Z",
            price=self.PRICE,
            seats_available=economy + business + galaxium,
            seats_economy_available=economy,
            seats_business_available=business,
            seats_galaxium_available=galaxium
        ))
        db_session.commit()
        return db_session.query(User).first(), db_session.query(Flight).first()

    @pytest.mark.parametrize("seat_class,multiplier", [("economy", 1), ("business", 1.5), ("galaxium", 2.5)])
    def test_book_each_class_price_paid(self, db_session, seat_class, multiplier):
        """Booking in each class records the class and the multiplied price."""
        user_obj, flight_obj = self._setup(db_session)

        result = booking.book_flight(db_session, user_obj.user_id, "Test User", flight_obj.flight_id, seat_class)

        assert result.status == "booked"
        assert result.seat_class == seat_class
        assert result.price_paid == self.PRICE * multiplier

    def test_book_default_class_is_economy(self, db_session):
        """Booking without a seat class defaults to economy."""
        user_obj, flight_obj = self._setup(db_session)

        result = booking.book_flight(db_session, user_obj.user_id, "Test User", flight_obj.flight_id)

        assert result.seat_class == "economy"
        assert result.price_paid == self.PRICE

    @pytest.mark.parametrize("seat_class", ["economy", "business", "galaxium"])
    def test_book_decrements_only_selected_class(self, db_session, seat_class):
        """Booking decrements only the selected class counter and the total."""
        user_obj, flight_obj = self._setup(db_session)

        booking.book_flight(db_session, user_obj.user_id, "Test User", flight_obj.flight_id, seat_class)

        db_session.refresh(flight_obj)
        expected = {"economy": 3, "business": 2, "galaxium": 1}
        expected[seat_class] -= 1
        assert flight_obj.seats_economy_available == expected["economy"]
        assert flight_obj.seats_business_available == expected["business"]
        assert flight_obj.seats_galaxium_available == expected["galaxium"]
        assert flight_obj.seats_available == 5

    def test_book_sold_out_class_with_other_seats(self, db_session):
        """A sold-out class is rejected even if other classes have seats."""
        user_obj, flight_obj = self._setup(db_session, economy=0, business=2, galaxium=1)

        result = booking.book_flight(db_session, user_obj.user_id, "Test User", flight_obj.flight_id, "economy")

        assert isinstance(result, ErrorResponse)
        assert result.error_code == "CLASS_SOLD_OUT"

        # Other classes remain bookable and nothing changed
        db_session.refresh(flight_obj)
        assert flight_obj.seats_available == 3
        result = booking.book_flight(db_session, user_obj.user_id, "Test User", flight_obj.flight_id, "business")
        assert result.status == "booked"

    def test_book_class_sells_out_after_last_seat(self, db_session):
        """Booking the last seat of a class makes that class sold out."""
        user_obj, flight_obj = self._setup(db_session, economy=2, business=2, galaxium=1)

        first = booking.book_flight(db_session, user_obj.user_id, "Test User", flight_obj.flight_id, "galaxium")
        second = booking.book_flight(db_session, user_obj.user_id, "Test User", flight_obj.flight_id, "galaxium")

        assert first.status == "booked"
        assert isinstance(second, ErrorResponse)
        assert second.error_code == "CLASS_SOLD_OUT"

    def test_book_invalid_seat_class(self, db_session):
        """An unknown seat class is rejected without changing seats."""
        user_obj, flight_obj = self._setup(db_session)

        result = booking.book_flight(db_session, user_obj.user_id, "Test User", flight_obj.flight_id, "first")

        assert isinstance(result, ErrorResponse)
        assert result.error_code == "INVALID_SEAT_CLASS"
        db_session.refresh(flight_obj)
        assert flight_obj.seats_available == 6

    @pytest.mark.parametrize("seat_class", ["economy", "business", "galaxium"])
    def test_cancel_restores_correct_class(self, db_session, seat_class):
        """Cancelling a booking restores the seat to the booked class only."""
        user_obj, flight_obj = self._setup(db_session)

        booked = booking.book_flight(db_session, user_obj.user_id, "Test User", flight_obj.flight_id, seat_class)
        result = booking.cancel_booking(db_session, booked.booking_id)

        assert result.status == "cancelled"
        db_session.refresh(flight_obj)
        assert flight_obj.seats_economy_available == 3
        assert flight_obj.seats_business_available == 2
        assert flight_obj.seats_galaxium_available == 1
        assert flight_obj.seats_available == 6
