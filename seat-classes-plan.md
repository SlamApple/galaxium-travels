# Implementation Plan: Seat Classes (Economy, Business, Galaxium)

## Top-Level Overview

Galaxium Travels is introducing tiered travel experiences with three distinct seat classes:
1. **Economy Class** — Standard base travel (1x base flight price)
2. **Business Class** — Enhanced comfort and services (1.5x base flight price)
3. **Galaxium Class** — Ultimate luxury suite experience (2.5x base flight price)

### Key Architectural & UX Principles
- **Separate Per-Class Seat Availability Tracking**:
  - `seats_economy_available`: Tracked independently. Booking an Economy seat decrements only Economy seats.
  - `seats_business_available`: Tracked independently. Booking a Business seat decrements only Business seats.
  - `seats_galaxium_available`: Tracked independently. Booking a Galaxium seat decrements only Galaxium seats.
  - Total `seats_available`: Sum of all remaining class seats (`seats_economy_available + seats_business_available + seats_galaxium_available`).
  - Independent Sold-Out State: If Economy seats are exhausted (0 available), Economy becomes unavailable while Business and Galaxium remain bookable if they have remaining capacity.
  - Class-Specific Cancellation: Cancelling a booking restores the seat count specifically to the class that was booked.
- **Flight Card Display**:
  - Displays starting price ("From $X").
  - Displays a dedicated per-class availability breakdown (e.g. mini badges/pills showing remaining seats for Economy, Business, and Galaxium).
- **Seat Class Selection Flow (Inside `BookingModal`)**:
  - Clicking "Book Now" opens the `BookingModal`.
  - Inside `BookingModal`, the user selects their class (Economy, Business, or Galaxium) with interactive option cards displaying class perks, individual remaining seat counts, and tier prices.
  - The "Total Price" in the modal dynamically updates based on the selected class.
  - Sold-out classes are disabled with a clear "Sold Out" indicator.
  - Submitting the booking records the chosen `seat_class` and calculated `price_paid`.
- **Booking History Display (`MyBookings` / `BookingCard`)**:
  - Each booking card in the booking history clearly displays the booked seat class with distinct cosmic badges (Economy, Business, or Galaxium) and the actual `price_paid`.

---

## Sub-Tasks

### Sub-Task 1: Backend Models and Schemas Update
- **Intent**: Extend database models and Pydantic schemas to store independent seat counts per class on flights and track class & price on bookings.
- **Expected Outcomes**:
  - `Flight` model stores `seats_economy_available`, `seats_business_available`, `seats_galaxium_available`, and aggregate `seats_available`.
  - `Booking` model stores `seat_class` (economy, business, galaxium) and `price_paid`.
  - Pydantic schemas (`FlightOut`, `BookingRequest`, `BookingOut`) provide per-class seat counts, computed class prices, and booking details.
- **Todo List**:
  - [x] Add `seats_economy_available`, `seats_business_available`, `seats_galaxium_available` columns to `Flight` in `booking_system_backend/models.py`.
  - [x] Add `seat_class` and `price_paid` columns to `Booking` in `booking_system_backend/models.py`.
  - [x] Update `FlightOut` schema with `seats_economy_available`, `seats_business_available`, `seats_galaxium_available`, `price_economy`, `price_business`, `price_galaxium` in `booking_system_backend/schemas.py`.
  - [x] Update `BookingRequest` (adding `seat_class: str = "economy"`) and `BookingOut` (adding `seat_class`, `price_paid`) in `booking_system_backend/schemas.py`.
- **Relevant Context**:
  - `booking_system_backend/models.py:Flight`, `Booking`
  - `booking_system_backend/schemas.py:FlightOut`, `BookingRequest`, `BookingOut`
- **Status**: `[x] done`

---

### Sub-Task 2: Backend Business Logic and API Endpoints
- **Intent**: Implement per-class availability checks, class-specific seat decrements and restorations, and pricing in the service layer and API routes.
- **Expected Outcomes**:
  - `book_flight` checks availability for the specific requested `seat_class`. If that class is 0, returns a `CLASS_SOLD_OUT` error even if other classes have seats.
  - Successfully booking decrements that specific class seat counter and the total seat counter.
  - `cancel_booking` restores the seat count to the exact `seat_class` of the cancelled booking.
  - MCP tools and REST endpoints support the `seat_class` parameter.
- **Todo List**:
  - [x] Update `book_flight` in `booking_system_backend/services/booking.py` to validate and decrement the requested `seat_class` counter and calculate `price_paid`.
  - [x] Update `cancel_booking` in `booking_system_backend/services/booking.py` to increment the specific `seat_class` counter.
  - [x] Update `list_flights` in `booking_system_backend/services/flight.py` to return the per-class seat counts and calculated class pricing.
  - [x] Update MCP tool and REST endpoint signatures and documentation in `booking_system_backend/server.py`.
- **Relevant Context**:
  - `booking_system_backend/services/booking.py:book_flight()`, `cancel_booking()`
  - `booking_system_backend/services/flight.py:list_flights()`
  - `booking_system_backend/server.py:book_flight`, `cancel_booking`
- **Status**: `[x] done`

---

### Sub-Task 3: Database Seeding and Migration
- **Intent**: Seed flights with explicit per-class seat capacities (~70% Economy, ~20% Business, ~10% Galaxium) and seed realistic bookings with assigned seat classes.
- **Expected Outcomes**:
  - `booking.db` contains flights with dedicated seat counts for Economy, Business, and Galaxium.
  - Demo bookings are assigned various seat classes with accurate `price_paid` values matching the class multipliers.
- **Todo List**:
  - [x] Update `seed()` in `booking_system_backend/seed.py` with explicit class seat numbers (e.g. Flight 1: 5 Economy, 2 Business, 1 Galaxium).
  - [x] Update demo booking generation to assign random seat classes, decrement appropriate class availability, and record `price_paid`.
  - [x] Run seed script to recreate `booking.db`.
- **Relevant Context**:
  - `booking_system_backend/seed.py:seed()`
- **Status**: `[x] done`

---

### Sub-Task 4: Backend Automated Tests
- **Intent**: Verify independent seat count isolation between classes, class sold-out conditions, and cancellation restorations.
- **Expected Outcomes**:
  - Unit tests verify booking in one class leaves other classes' seat counts unchanged.
  - Unit tests verify attempting to book a sold-out class is rejected when other classes still have seats.
  - Unit tests verify cancelling a booking restores the seat to the exact class.
  - REST endpoint tests pass with seat class request and response schemas.
- **Todo List**:
  - [x] Add tests for class seat isolation and capacity enforcement in `booking_system_backend/tests/test_services.py`.
  - [x] Add tests for class-specific cancellation in `booking_system_backend/tests/test_services.py`.
  - [x] Update REST endpoint tests in `booking_system_backend/tests/test_rest.py`.
- **Relevant Context**:
  - `booking_system_backend/tests/test_services.py`
  - `booking_system_backend/tests/test_rest.py`
- **Status**: `[x] done`

---

### Sub-Task 5: Frontend Types and API Client Update
- **Intent**: Align frontend TypeScript definitions and API client functions with independent class seat counts and booking payloads.
- **Expected Outcomes**:
  - `Flight` interface has `seats_economy_available`, `seats_business_available`, `seats_galaxium_available`, and class pricing fields.
  - `Booking` interface includes `seat_class` and `price_paid`.
  - `BookingRequest` accepts optional or required `seat_class`.
- **Todo List**:
  - [x] Update `Flight`, `Booking`, and `BookingRequest` interfaces in `booking_system_frontend/src/types/index.ts`.
  - [x] Update `bookFlight` API call in `booking_system_frontend/src/services/api.ts`.
- **Relevant Context**:
  - `booking_system_frontend/src/types/index.ts`
  - `booking_system_frontend/src/services/api.ts`
- **Status**: `[x] done`

---

### Sub-Task 6: Frontend UI Components for Seat Class Selection & Display
- **Intent**: Implement per-class availability badges on flight cards, in-modal class selector with perks and dynamic pricing, and class badges on bookings in booking history.
- **Expected Outcomes**:
  - `FlightCard` displays starting price ("From $X") and a small breakdown of seats available for Economy, Business, and Galaxium.
  - `BookingModal` embeds an interactive class selector where the user picks Economy, Business, or Galaxium as part of confirming the booking. Shows perks, individual class availability, disabled state for sold-out classes, and dynamic Total Price calculation.
  - `BookingCard` displays a stylized badge with cosmic theme colors for the booked class (Economy, Business, or Galaxium) and the actual `price_paid` in booking history.
- **Todo List**:
  - [x] Update `FlightCard.tsx` with starting price label and per-class availability pills (Economy, Business, Galaxium).
  - [x] Build the class selection component inside `BookingModal.tsx` allowing the user to pick Economy, Business, or Galaxium with live price updates and sold-out guards.
  - [x] Update `BookingCard.tsx` with class badge and `price_paid` display.
- **Relevant Context**:
  - `booking_system_frontend/src/components/flights/FlightCard.tsx`
  - `booking_system_frontend/src/components/bookings/BookingModal.tsx`
  - `booking_system_frontend/src/components/bookings/BookingCard.tsx`
- **Status**: `[x] done`
