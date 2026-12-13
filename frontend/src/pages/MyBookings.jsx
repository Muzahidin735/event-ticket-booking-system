
import { useCallback, useEffect, useState } from "react";
import {
  CalendarDays,
  Clock,
  MapPin,
  Ticket,
  XCircle,
} from "lucide-react";

import api from "../api/axios";

const PAGE_LOAD_TIME = Date.now();

function formatDate(value) {
  return new Date(value).toLocaleString("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

function BookingCard({ booking, onCancel, cancellingId }) {
  const isCancelled = booking.status === "cancelled";
  const eventStarted =
  new Date(booking.event_date_time).getTime() <= PAGE_LOAD_TIME;

  const canCancel = !isCancelled && !eventStarted;
  const isCancelling = cancellingId === booking.id;

  return (
    <article className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">
            Booking #{booking.id}
          </span>

          <h2 className="mt-2 text-xl font-bold text-slate-900">
            {booking.event_name}
          </h2>

          <p className="mt-1 flex items-center gap-2 text-sm text-slate-500">
            <MapPin size={16} />
            {booking.event_venue}
          </p>
        </div>

        <span
          className={`rounded-full px-3 py-1 text-xs font-semibold ${
            isCancelled
              ? "bg-red-50 text-red-700"
              : "bg-emerald-50 text-emerald-700"
          }`}
        >
          {isCancelled ? "Cancelled" : "Confirmed"}
        </span>
      </div>

      <div className="mt-6 grid gap-5 border-t border-slate-100 pt-5 sm:grid-cols-2 lg:grid-cols-4">
        <div>
          <p className="text-xs text-slate-500">Event date</p>
          <p className="mt-2 flex items-center gap-2 text-sm font-semibold text-slate-800">
            <CalendarDays size={16} className="text-indigo-500" />
            {formatDate(booking.event_date_time)}
          </p>
        </div>

        <div>
          <p className="text-xs text-slate-500">Tickets</p>
          <p className="mt-2 flex items-center gap-2 text-sm font-semibold text-slate-800">
            <Ticket size={16} className="text-indigo-500" />
            {booking.tickets}
          </p>
        </div>

        <div>
          <p className="text-xs text-slate-500">Total price</p>
          <p className="mt-2 text-sm font-bold text-slate-900">
            ₹{Number(booking.total_price).toLocaleString("en-IN", {
              minimumFractionDigits: 2,
            })}
          </p>
        </div>

        <div>
          <p className="text-xs text-slate-500">Booked on</p>
          <p className="mt-2 flex items-center gap-2 text-sm font-semibold text-slate-800">
            <Clock size={16} className="text-indigo-500" />
            {formatDate(booking.booked_at)}
          </p>
        </div>
      </div>

      <div className="mt-5 flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 pt-5">
        <p className="text-xs text-slate-500">
          Ticket price at booking: ₹
          {Number(booking.unit_price).toLocaleString("en-IN", {
            minimumFractionDigits: 2,
          })}
        </p>

        {canCancel && (
          <button
            type="button"
            onClick={() => onCancel(booking)}
            disabled={isCancelling}
            className="flex items-center gap-2 rounded-xl border border-red-200 px-4 py-2.5 text-sm font-semibold text-red-600 transition hover:bg-red-50 disabled:opacity-60"
          >
            <XCircle size={17} />
            {isCancelling ? "Cancelling..." : "Cancel booking"}
          </button>
        )}

        {!isCancelled && eventStarted && (
          <span className="text-xs font-medium text-slate-500">
            Cancellation unavailable — event has started.
          </span>
        )}
      </div>
    </article>
  );
}

export default function MyBookings() {
  const [bookings, setBookings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [cancellingId, setCancellingId] = useState(null);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const fetchBookings = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const response = await api.get("/bookings/me/");
      setBookings(response.data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to load your bookings. Please try again."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
  let active = true;

  async function loadBookings() {
    try {
      const response = await api.get("/bookings/me/");
      if (active) setBookings(response.data);
    } catch (err) {
      if (active) {
        setError(
          err.response?.data?.detail ||
            "Unable to load your bookings. Please try again."
        );
      }
    } finally {
      if (active) setLoading(false);
    }
  }

  loadBookings();

  return () => {
    active = false;
  };
}, []);

  async function handleCancel(booking) {
    const confirmed = window.confirm(
      `Are you sure you want to cancel your booking for "${booking.event_name}"?`
    );

    if (!confirmed) return;

    setCancellingId(booking.id);
    setError("");
    setNotice("");

    try {
      await api.post(`/bookings/${booking.id}/cancel/`);

      setNotice(
        `Your booking for ${booking.event_name} has been cancelled successfully.`
      );

      await fetchBookings();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to cancel this booking. Please try again."
      );
    } finally {
      setCancellingId(null);
    }
  }

  return (
    <div className="mx-auto max-w-7xl px-5 py-10 lg:px-8">
      <section className="rounded-3xl bg-gradient-to-r from-indigo-700 to-slate-900 px-7 py-9 text-white sm:px-10">
        <p className="text-sm font-semibold uppercase tracking-[0.2em] text-indigo-200">
          Your activity
        </p>
        <h1 className="mt-3 text-3xl font-bold sm:text-4xl">
          My bookings
        </h1>
        <p className="mt-3 text-sm text-indigo-100 sm:text-base">
          View your reservations and manage your event tickets.
        </p>
      </section>

      <section className="mt-9">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-2xl font-bold text-slate-900">
              Booking history
            </h2>
            <p className="mt-1 text-sm text-slate-500">
              Your confirmed and cancelled reservations.
            </p>
          </div>

          <span className="rounded-full bg-indigo-50 px-4 py-2 text-sm font-semibold text-indigo-700">
            {bookings.length} bookings
          </span>
        </div>

        {notice && (
          <div
            role="status"
            className="mt-5 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-800"
          >
            {notice}
          </div>
        )}

        {error && (
          <div
            role="alert"
            className="mt-5 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700"
          >
            {error}
          </div>
        )}

        {loading ? (
          <div className="flex min-h-64 items-center justify-center">
            <div className="h-10 w-10 animate-spin rounded-full border-4 border-indigo-200 border-t-indigo-600" />
          </div>
        ) : bookings.length === 0 ? (
          <div className="mt-7 rounded-2xl border border-dashed border-slate-300 bg-white px-6 py-16 text-center">
            <Ticket size={36} className="mx-auto text-slate-400" />
            <h3 className="mt-4 text-lg font-semibold text-slate-800">
              No bookings yet
            </h3>
            <p className="mt-2 text-sm text-slate-500">
              Your event reservations will appear here.
            </p>
          </div>
        ) : (
          <div className="mt-7 space-y-5">
            {bookings.map((booking) => (
              <BookingCard
                key={booking.id}
                booking={booking}
                onCancel={handleCancel}
                cancellingId={cancellingId}
              />
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
