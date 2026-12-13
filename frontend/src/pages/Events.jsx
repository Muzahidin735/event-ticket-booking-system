
import { useCallback, useEffect, useState } from "react";
import {
  CalendarDays,
  MapPin,
  Search,
  SlidersHorizontal,
  Ticket,
  X,
} from "lucide-react";

import api from "../api/axios";

function formatDate(value) {
  return new Date(value).toLocaleString("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

function isEventStarted(value) {
  return new Date(value).getTime() <= Date.now();
}

function EventCard({ event, onBook }) {
  const [tickets, setTickets] = useState(1);
  const started = isEventStarted(event.date_time);
  const soldOut = event.available_seats <= 0;

  return (
    <article className="flex flex-col rounded-2xl border border-slate-200 bg-white p-6 shadow-sm transition hover:-translate-y-1 hover:shadow-lg">
      <div className="flex items-start justify-between gap-3">
        <span className="rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700">
          {event.category}
        </span>
        <span
          className={`text-xs font-semibold ${
            soldOut ? "text-red-600" : "text-emerald-600"
          }`}
        >
          {soldOut ? "Sold out" : `${event.available_seats} seats left`}
        </span>
      </div>

      <h2 className="mt-5 text-xl font-bold text-slate-900">
        {event.name}
      </h2>

      <div className="mt-4 space-y-3 text-sm text-slate-600">
        <p className="flex items-center gap-2">
          <MapPin size={17} className="shrink-0 text-indigo-500" />
          {event.venue}
        </p>
        <p className="flex items-center gap-2">
          <CalendarDays size={17} className="shrink-0 text-indigo-500" />
          {formatDate(event.date_time)}
        </p>
      </div>

      <div className="mt-6 flex items-end justify-between border-t border-slate-100 pt-5">
        <div>
          <p className="text-xs text-slate-500">Ticket price</p>
          <p className="mt-1 text-2xl font-bold text-slate-900">
            ₹{Number(event.ticket_price).toLocaleString("en-IN")}
          </p>
        </div>

        <div className="text-right">
          <label
            htmlFor={`tickets-${event.id}`}
            className="mb-1 block text-xs text-slate-500"
          >
            Tickets
          </label>
          <input
            id={`tickets-${event.id}`}
            type="number"
            min="1"
            max={event.available_seats}
            value={tickets}
            disabled={started || soldOut}
            onChange={(e) => {
              const value = e.target.value;
              setTickets(value === "" ? "" : Number(value));
            }}
            className="w-20 rounded-lg border border-slate-300 px-2 py-2 text-center outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100 disabled:bg-slate-100"
          />
        </div>
      </div>

      <div className="mt-5 flex items-center justify-between gap-3">
        <p className="text-sm font-semibold text-slate-700">
          Total: ₹
          {(
            Number(event.ticket_price) *
            (Number.isInteger(tickets) && tickets > 0 ? tickets : 0)
          ).toLocaleString("en-IN", { minimumFractionDigits: 2 })}
        </p>

        <button
          type="button"
          disabled={
            started ||
            soldOut ||
            !Number.isInteger(tickets) ||
            tickets < 1 ||
            tickets > event.available_seats
          }
          onClick={() => onBook(event, tickets)}
          className="rounded-xl bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:bg-slate-300"
        >
          {started ? "Event started" : soldOut ? "Sold out" : "Book now"}
        </button>
      </div>
    </article>
  );
}

export default function Events() {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const [filters, setFilters] = useState({
    search: "",
    start_date: "",
    end_date: "",
    min_price: "",
    max_price: "",
  });

  const fetchEvents = useCallback(async (params = {}) => {
    setLoading(true);
    setError("");

    try {
      const response = await api.get("/events/", { params });
      setEvents(response.data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to load events. Please try again."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
  let active = true;

  async function loadEvents() {
    try {
      const response = await api.get("/events/");
      if (active) {
        setEvents(response.data);
      }
    } catch (err) {
      if (active) {
        setError(
          err.response?.data?.detail ||
            "Unable to load events. Please try again."
        );
      }
    } finally {
      if (active) {
        setLoading(false);
      }
    }
  }

  loadEvents();

  return () => {
    active = false;
  };
}, []);

  function handleFilterChange(event) {
    setFilters((previous) => ({
      ...previous,
      [event.target.name]: event.target.value,
    }));
  }

  async function handleSearch(event) {
    event.preventDefault();
    setNotice("");

    const params = {};

    Object.entries(filters).forEach(([key, value]) => {
      if (value !== "") {
        params[key] = value;
      }
    });

    await fetchEvents(params);
  }

  function clearFilters() {
    const emptyFilters = {
      search: "",
      start_date: "",
      end_date: "",
      min_price: "",
      max_price: "",
    };

    setFilters(emptyFilters);
    setNotice("");
    fetchEvents();
  }

  async function handleBook(event, tickets) {
    setNotice("");
    setError("");

    try {
      await api.post(`/events/${event.id}/book/`, { tickets });

      setNotice(`Successfully booked ${tickets} ticket(s) for ${event.name}.`);
      await fetchEvents(
        Object.fromEntries(
          Object.entries(filters).filter(([, value]) => value !== "")
        )
      );
    } catch (err) {
      const message =
        err.response?.data?.detail ||
        "Booking failed. Please check availability and try again.";

      setError(message);
    }
  }

  return (
    <div className="mx-auto max-w-7xl px-5 py-10 lg:px-8">
      <section className="overflow-hidden rounded-3xl bg-gradient-to-r from-indigo-700 to-slate-900 px-7 py-10 text-white sm:px-10">
        <p className="text-sm font-semibold uppercase tracking-[0.2em] text-indigo-200">
          Discover experiences
        </p>
        <h1 className="mt-3 text-3xl font-bold sm:text-4xl">
          Find your next great event.
        </h1>
        <p className="mt-3 max-w-xl text-sm leading-6 text-indigo-100 sm:text-base">
          Explore upcoming events, find the right seats, and book your tickets
          in just a few clicks.
        </p>
      </section>

      <section className="mt-9">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-2xl font-bold text-slate-900">
              Upcoming events
            </h2>
            <p className="mt-1 text-sm text-slate-500">
              Discover events and reserve your tickets.
            </p>
          </div>
          <span className="rounded-full bg-indigo-50 px-4 py-2 text-sm font-semibold text-indigo-700">
            {events.length} events
          </span>
        </div>

        <form
          onSubmit={handleSearch}
          className="mt-6 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"
        >
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-5">
            <div className="lg:col-span-2">
              <label className="mb-2 block text-sm font-medium text-slate-700">
                Search events
              </label>
              <div className="relative">
                <Search
                  size={18}
                  className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
                />
                <input
                  name="search"
                  value={filters.search}
                  onChange={handleFilterChange}
                  placeholder="Name, venue or category"
                  className="w-full rounded-xl border border-slate-300 py-3 pl-10 pr-3 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
                />
              </div>
            </div>

            <div>
              <label className="mb-2 block text-sm font-medium text-slate-700">
                From date
              </label>
              <input
                type="date"
                name="start_date"
                value={filters.start_date}
                onChange={handleFilterChange}
                className="w-full rounded-xl border border-slate-300 px-3 py-3 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
              />
            </div>

            <div>
              <label className="mb-2 block text-sm font-medium text-slate-700">
                To date
              </label>
              <input
                type="date"
                name="end_date"
                value={filters.end_date}
                onChange={handleFilterChange}
                className="w-full rounded-xl border border-slate-300 px-3 py-3 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
              />
            </div>

            <div className="grid grid-cols-2 gap-2">
              <div>
                <label className="mb-2 block text-sm font-medium text-slate-700">
                  Min ₹
                </label>
                <input
                  type="number"
                  name="min_price"
                  min="0"
                  step="0.01"
                  value={filters.min_price}
                  onChange={handleFilterChange}
                  placeholder="0"
                  className="w-full rounded-xl border border-slate-300 px-3 py-3 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
                />
              </div>
              <div>
                <label className="mb-2 block text-sm font-medium text-slate-700">
                  Max ₹
                </label>
                <input
                  type="number"
                  name="max_price"
                  min="0"
                  step="0.01"
                  value={filters.max_price}
                  onChange={handleFilterChange}
                  placeholder="Any"
                  className="w-full rounded-xl border border-slate-300 px-3 py-3 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
                />
              </div>
            </div>
          </div>

          <div className="mt-5 flex flex-wrap gap-3">
            <button
              type="submit"
              disabled={loading}
              className="flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-60"
            >
              <SlidersHorizontal size={17} />
              Apply filters
            </button>
            <button
              type="button"
              onClick={clearFilters}
              className="flex items-center gap-2 rounded-xl border border-slate-300 px-5 py-3 text-sm font-semibold text-slate-600 hover:bg-slate-50"
            >
              <X size={17} />
              Clear
            </button>
          </div>
        </form>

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
        ) : events.length === 0 ? (
          <div className="mt-7 rounded-2xl border border-dashed border-slate-300 bg-white px-6 py-16 text-center">
            <Ticket size={36} className="mx-auto text-slate-400" />
            <h3 className="mt-4 text-lg font-semibold text-slate-800">
              No events found
            </h3>
            <p className="mt-2 text-sm text-slate-500">
              Try changing your search or filters.
            </p>
          </div>
        ) : (
          <div className="mt-7 grid gap-6 sm:grid-cols-2 xl:grid-cols-3">
            {events.map((event) => (
              <EventCard
                key={event.id}
                event={event}
                onBook={handleBook}
              />
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
