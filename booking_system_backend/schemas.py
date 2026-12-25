from pydantic import BaseModel, EmailStr, computed_field
from typing import Optional


class FlightOut(BaseModel):
    flight_id: int
    origin: str
    destination: str
    departure_time: str
    arrival_time: str
    price: int
    seats_available: int
    seats_economy_available: int = 0
    seats_business_available: int = 0
    seats_galaxium_available: int = 0

    @computed_field
    @property
    def price_economy(self) -> int:
        return self.price

    @computed_field
    @property
    def price_business(self) -> int:
        return round(self.price * 1.5)

    @computed_field
    @property
    def price_galaxium(self) -> int:
        return round(self.price * 2.5)

    class Config:
        from_attributes = True


class BookingRequest(BaseModel):
    user_id: int
    name: str
    flight_id: int
    seat_class: str = "economy"


class BookingOut(BaseModel):
    booking_id: int
    user_id: int
    flight_id: int
    status: str
    booking_time: str
    seat_class: str = "economy"
    price_paid: int = 0

    class Config:
        from_attributes = True


class UserRegistration(BaseModel):
    name: str
    email: EmailStr


class UserOut(BaseModel):
    user_id: int
    name: str
    email: str

    class Config:
        from_attributes = True


class ErrorResponse(BaseModel):
    success: bool = False
    error: str
    error_code: str
    details: Optional[str] = None
