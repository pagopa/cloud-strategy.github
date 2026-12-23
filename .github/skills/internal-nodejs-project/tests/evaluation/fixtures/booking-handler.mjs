import { bookings } from "./bookings-table.mjs";

export async function postBooking(request, response) {
  try {
    const { room, from, to } = request.body;
    const nights = (Date.parse(to) - Date.parse(from)) / 86_400_000;
    const price = nights >= 7 ? nights * 80 * 0.9 : nights * 80;
    await bookings.insert({ room, from, to, price });
    response.status(201).json({ room, nights, price });
  } catch (error) {
    response.status(500).json({ message: `Sorry! ${error.message}` });
  }
}
