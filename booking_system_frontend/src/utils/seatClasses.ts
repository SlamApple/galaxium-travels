import type { Flight, SeatClass } from '../types';

export interface SeatClassInfo {
  id: SeatClass;
  label: string;
  multiplier: number;
  perks: string;
  badgeClass: string;
}

export const SEAT_CLASSES: SeatClassInfo[] = [
  {
    id: 'economy',
    label: 'Economy',
    multiplier: 1,
    perks: 'Standard seating, complimentary snacks, and in-flight entertainment',
    badgeClass: 'bg-cosmic-purple/20 text-cosmic-purple border-cosmic-purple/40',
  },
  {
    id: 'business',
    label: 'Business',
    multiplier: 1.5,
    perks: 'Extra legroom, lie-flat recline, priority boarding, and gourmet dining',
    badgeClass: 'bg-solar-orange/20 text-solar-orange border-solar-orange/40',
  },
  {
    id: 'galaxium',
    label: 'Galaxium',
    multiplier: 2.5,
    perks: 'Private zero-gravity suite, personal concierge, and panoramic star-view window',
    badgeClass: 'bg-nebula-pink/20 text-nebula-pink border-nebula-pink/40',
  },
];

export const getSeatClassInfo = (seatClass: SeatClass): SeatClassInfo =>
  SEAT_CLASSES.find((c) => c.id === seatClass) ?? SEAT_CLASSES[0];

export const getClassPrice = (flight: Flight, seatClass: SeatClass): number =>
  flight[`price_${seatClass}`] ?? Math.round(flight.price * getSeatClassInfo(seatClass).multiplier);

export const getClassSeats = (flight: Flight, seatClass: SeatClass): number =>
  flight[`seats_${seatClass}_available`];
