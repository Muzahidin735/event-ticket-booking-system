
import { useCallback, useEffect, useState } from "react";
import {
  CalendarDays,
  Edit,
  Plus,
  RefreshCw,
  Search,
  Trash2,
  Users,
  X,
} from "lucide-react";

import api from "../api/axios";

const emptyForm = {
  event_code: "",
  name: "",
  venue: "",
  category: "",
  date_time: "",
  ticket_price: "",
  available_seats: "",
};

function toLocalDateTime(value) {
  if (!value) return "";
  const date = new Date(value);
  return new Date(date.getTime() - date.getTimezoneOffset() * 60000)
    .toISOString()
    .slice(0, 16);
}

function getErrorMessage(error) {
  const data = error.response?.data;

  if (!data) return "Something went wrong. Please try again.";
  if (typeof data.detail === "string") return data.detail;

  if (typeof data === "object") {
    return Object.entries(data)
      .map(([field, messages]) => {
        const message = Array.isArray(messages)
          ? messages.join(" ")
          : String(messages);
        return `${field}: ${message}`;
      })
      .join(" ");
  }

  return "Something went wrong. Please try again.";
}

function formatDate(value) {
  return new Date(value).toLocaleString("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

export default function AdminEvents() {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [form, setForm] = useState(emptyForm);
  const [editingId, setEditingId] = useState(null);
  const [search, setSearch] = useState("");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const fetchEvents = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const response = await api.get("/events/");
      const data = response.data;
      setEvents(Array.isArray(data) ? data : data.results || []);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
  let active = true;

  async function loadEvents() {
    try {
      const response = await api.get("/events/");
      const data = response.data;

      if (active) {
        setEvents(Array.isArray(data) ? data : data.results || []);
      }
    } catch (err) {
      if (active) setError(getErrorMessage(err));
    } finally {
      if (active) setLoading(false);
    }
  }

  loadEvents();

  return () => {
    active = false;
  };
}, []);

  function handleChange(event) {
    const { name, value } = event.target;
    setForm((current) => ({ ...current, [name]: value }));
  }

  function resetForm() {
    setForm(emptyForm);
    setEditingId(null);
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setSaving(true);
    setError("");
    setNotice("");

    const payload = {
      ...form,
      date_time: new Date(form.date_time).toISOString(),
      ticket_price: form.ticket_price,
      available_seats: Number(form.available_seats),
    };

    try {
      if (editingId) {
        await api.patch(`/events/${editingId}/`, payload);
        setNotice("Event updated successfully.");
      } else {
        await api.post("/events/create/", payload);
        setNotice("Event created successfully.");
      }

      resetForm();
      await fetchEvents();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  function handleEdit(event) {
    setEditingId(event.id);
    setForm({
      event_code: event.event_code,
      name: event.name,
      venue: event.venue,
      category: event.category,
      date_time: toLocalDateTime(event.date_time),
      ticket_price: event.ticket_price,
      available_seats: event.available_seats,
    });
    setError("");
    setNotice("");
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  async function handleDelete(event) {
    const confirmed = window.confirm(
      `Are you sure you want to delete "${event.name}"?`
    );

    if (!confirmed) return;

    setError("");
    setNotice("");

    try {
      await api.delete(`/events/${event.id}/`);
      setNotice(`${event.name} was deleted successfully.`);
      await fetchEvents();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  }

  async function handleAddSeats(event) {
    const value = window.prompt(
      `How many seats would you like to add to "${event.name}"?`
    );

    if (value === null) return;

    const seats = Number(value);

    if (!Number.isInteger(seats) || seats < 1) {
      setError("Please enter a valid positive whole number of seats.");
      return;
    }

    setError("");
    setNotice("");

    try {
      await api.post(`/events/${event.id}/add-seats/`, { seats });
      setNotice(`${seats} seats added to ${event.name}.`);
      await fetchEvents();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  }

  const filteredEvents = events.filter((event) => {
    const query = search.toLowerCase();
    return (
      event.name.toLowerCase().includes(query) ||
      event.event_code.toLowerCase().includes(query) ||
      event.venue.toLowerCase().includes(query) ||
      event.category.toLowerCase().includes(query)
    );
  });

  return (
    <div className="mx-auto max-w-7xl px-5 py-10 lg:px-8">
      <section className="rounded-3xl bg-gradient-to-r from-slate-900 to-indigo-800 px-7 py-9 text-white sm:px-10">
        <p className="text-sm font-semibold uppercase tracking-[0.2em] text-indigo-200">
          Administration
        </p>
        <h1 className="mt-3 text-3xl font-bold sm:text-4xl">
          Manage events
        </h1>
        <p className="mt-3 text-sm text-indigo-100 sm:text-base">
          Create events, update details, manage availability, and maintain
          your event listings.
        </p>
      </section>

      {notice && (
        <div
          role="status"
          className="mt-6 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-800"
        >
          {notice}
        </div>
      )}

      {error && (
        <div
          role="alert"
          className="mt-6 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700"
        >
          {error}
        </div>
      )}

      <section className="mt-9 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex items-center justify-between gap-3">
          <div>
            <h2 className="text-xl font-bold text-slate-900">
              {editingId ? "Edit event" : "Create a new event"}
            </h2>
            <p className="mt-1 text-sm text-slate-500">
              {editingId
                ? "Update the selected event's information."
                : "Enter the details to publish a new event."}
            </p>
          </div>

          {editingId && (
            <button
              type="button"
              onClick={resetForm}
              className="flex items-center gap-1 rounded-lg px-3 py-2 text-sm font-medium text-slate-500 hover:bg-slate-100"
            >
              <X size={16} />
              Cancel
            </button>
          )}
        </div>

        <form onSubmit={handleSubmit} className="mt-6 grid gap-5 sm:grid-cols-2">
          {[
            ["event_code", "Event code", "EVT004"],
            ["name", "Event name", "Technology Conference"],
            ["venue", "Venue", "Convention Centre"],
            ["category", "Category", "Technology"],
          ].map(([name, label, placeholder]) => (
            <label key={name} className="block">
              <span className="mb-2 block text-sm font-medium text-slate-700">
                {label}
              </span>
              <input
                name={name}
                value={form[name]}
                onChange={handleChange}
                placeholder={placeholder}
                required
                maxLength={name === "event_code" ? 20 : 255}
                className="w-full rounded-xl border border-slate-300 px-4 py-3 text-sm outline-none transition focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
              />
            </label>
          ))}

          <label className="block">
            <span className="mb-2 block text-sm font-medium text-slate-700">
              Event date and time
            </span>
            <input
              type="datetime-local"
              name="date_time"
              value={form.date_time}
              onChange={handleChange}
              required
              className="w-full rounded-xl border border-slate-300 px-4 py-3 text-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
            />
          </label>

          <label className="block">
            <span className="mb-2 block text-sm font-medium text-slate-700">
              Ticket price (₹)
            </span>
            <input
              type="number"
              name="ticket_price"
              value={form.ticket_price}
              onChange={handleChange}
              min="0"
              step="0.01"
              required
              placeholder="499"
              className="w-full rounded-xl border border-slate-300 px-4 py-3 text-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
            />
          </label>

          <label className="block">
            <span className="mb-2 block text-sm font-medium text-slate-700">
              Available seats
            </span>
            <input
              type="number"
              name="available_seats"
              value={form.available_seats}
              onChange={handleChange}
              min="0"
              step="1"
              required
              placeholder="100"
              className="w-full rounded-xl border border-slate-300 px-4 py-3 text-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
            />
          </label>

          <div className="flex items-end gap-3 sm:col-span-2">
            <button
              type="submit"
              disabled={saving}
              className="flex items-center justify-center gap-2 rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-indigo-700 disabled:opacity-60"
            >
              {editingId ? <Edit size={17} /> : <Plus size={17} />}
              {saving
                ? "Saving..."
                : editingId
                  ? "Update event"
                  : "Create event"}
            </button>

            {editingId && (
              <button
                type="button"
                onClick={resetForm}
                className="rounded-xl border border-slate-300 px-5 py-3 text-sm font-semibold text-slate-600 hover:bg-slate-50"
              >
                Clear
              </button>
            )}
          </div>
        </form>
      </section>

      <section className="mt-10">
        <div className="flex flex-wrap items-end justify-between gap-4">
          <div>
            <h2 className="text-2xl font-bold text-slate-900">
              Existing events
            </h2>
            <p className="mt-1 text-sm text-slate-500">
              Manage your upcoming event listings.
            </p>
          </div>

          <button
            type="button"
            onClick={fetchEvents}
            className="flex items-center gap-2 rounded-xl border border-slate-300 bg-white px-4 py-2.5 text-sm font-semibold text-slate-600 hover:bg-slate-50"
          >
            <RefreshCw size={16} />
            Refresh
          </button>
        </div>

        <div className="mt-5 flex items-center gap-3 rounded-xl border border-slate-200 bg-white px-4 py-3">
          <Search size={18} className="text-slate-400" />
          <input
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            placeholder="Search by event, code, venue, or category..."
            className="w-full bg-transparent text-sm outline-none"
          />
        </div>

        {loading ? (
          <div className="flex min-h-48 items-center justify-center">
            <div className="h-9 w-9 animate-spin rounded-full border-4 border-indigo-200 border-t-indigo-600" />
          </div>
        ) : filteredEvents.length === 0 ? (
          <div className="mt-5 rounded-2xl border border-dashed border-slate-300 bg-white px-6 py-14 text-center">
            <CalendarDays size={34} className="mx-auto text-slate-400" />
            <p className="mt-3 font-semibold text-slate-800">
              No events found
            </p>
            <p className="mt-1 text-sm text-slate-500">
              Create an event or try a different search.
            </p>
          </div>
        ) : (
          <div className="mt-5 grid gap-5 lg:grid-cols-2">
            {filteredEvents.map((event) => (
              <article
                key={event.id}
                className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"
              >
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div>
                    <p className="text-xs font-semibold uppercase tracking-wider text-indigo-600">
                      {event.event_code}
                    </p>
                    <h3 className="mt-2 text-lg font-bold text-slate-900">
                      {event.name}
                    </h3>
                    <p className="mt-1 text-sm text-slate-500">
                      {event.venue} · {event.category}
                    </p>
                  </div>
                  <span className="rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700">
                    ₹{Number(event.ticket_price).toLocaleString("en-IN")}
                  </span>
                </div>

                <div className="mt-5 grid grid-cols-2 gap-4 border-t border-slate-100 pt-5">
                  <div>
                    <p className="text-xs text-slate-500">Date and time</p>
                    <p className="mt-1 text-sm font-semibold text-slate-800">
                      {formatDate(event.date_time)}
                    </p>
                  </div>
                  <div>
                    <p className="text-xs text-slate-500">Available seats</p>
                    <p className="mt-1 flex items-center gap-2 text-sm font-semibold text-slate-800">
                      <Users size={16} className="text-indigo-500" />
                      {event.available_seats}
                    </p>
                  </div>
                </div>

                <div className="mt-5 flex flex-wrap gap-2 border-t border-slate-100 pt-5">
                  <button
                    type="button"
                    onClick={() => handleEdit(event)}
                    className="flex items-center gap-2 rounded-lg border border-indigo-200 px-3 py-2 text-sm font-semibold text-indigo-700 hover:bg-indigo-50"
                  >
                    <Edit size={15} />
                    Edit
                  </button>

                  <button
                    type="button"
                    onClick={() => handleAddSeats(event)}
                    className="flex items-center gap-2 rounded-lg border border-emerald-200 px-3 py-2 text-sm font-semibold text-emerald-700 hover:bg-emerald-50"
                  >
                    <Plus size={15} />
                    Add seats
                  </button>

                  <button
                    type="button"
                    onClick={() => handleDelete(event)}
                    className="flex items-center gap-2 rounded-lg border border-red-200 px-3 py-2 text-sm font-semibold text-red-600 hover:bg-red-50"
                  >
                    <Trash2 size={15} />
                    Delete
                  </button>
                </div>
              </article>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
