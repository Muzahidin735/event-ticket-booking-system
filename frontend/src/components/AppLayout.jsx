
import { CalendarDays, LogOut, Shield, Ticket } from "lucide-react";
import { NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function AppLayout() {
  const { user, logout, isAdmin } = useAuth();

  return (
    <div className="min-h-screen bg-slate-50">
      <header className="sticky top-0 z-40 border-b border-slate-200 bg-white/95 backdrop-blur">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-5 py-4 lg:px-8">
          <NavLink to="/" className="flex items-center gap-2">
            <div className="rounded-xl bg-indigo-600 p-2 text-white">
              <CalendarDays size={22} />
            </div>
            <span className="text-xl font-bold tracking-tight text-slate-900">
              Evently
            </span>
          </NavLink>

          <nav className="flex items-center gap-3 sm:gap-6">
            <NavLink
              to="/"
              end
              className={({ isActive }) =>
                `hidden text-sm font-semibold sm:inline ${
                  isActive
                    ? "text-indigo-600"
                    : "text-slate-600 hover:text-indigo-600"
                }`
              }
            >
              Explore events
            </NavLink>

            <NavLink
              to="/bookings"
              className={({ isActive }) =>
                `flex items-center gap-2 text-sm font-semibold ${
                  isActive
                    ? "text-indigo-600"
                    : "text-slate-600 hover:text-indigo-600"
                }`
              }
            >
              <Ticket size={17} />
              <span className="hidden sm:inline">My bookings</span>
            </NavLink>

            {isAdmin && (
              <NavLink
                to="/admin/events"
                className={({ isActive }) =>
                  `flex items-center gap-2 text-sm font-semibold ${
                    isActive
                      ? "text-indigo-600"
                      : "text-slate-600 hover:text-indigo-600"
                  }`
                }
              >
                <Shield size={17} />
                <span className="hidden sm:inline">Admin</span>
              </NavLink>
            )}

            <div className="hidden border-l border-slate-200 pl-5 sm:block">
              <p className="text-sm font-semibold text-slate-800">
                {user?.username}
              </p>
              <p className="text-xs text-slate-500">
                {isAdmin ? "Administrator" : "Customer"}
              </p>
            </div>

            <button
              onClick={logout}
              className="flex items-center gap-2 rounded-lg border border-slate-200 px-3 py-2 text-sm font-medium text-slate-600 transition hover:border-red-200 hover:bg-red-50 hover:text-red-600"
            >
              <LogOut size={16} />
              <span className="hidden sm:inline">Sign out</span>
            </button>
          </nav>
        </div>
      </header>

      <main>
        <Outlet />
      </main>

      <footer className="mt-16 border-t border-slate-200 bg-white">
        <div className="mx-auto max-w-7xl px-5 py-6 text-center text-sm text-slate-500 lg:px-8">
          © {new Date().getFullYear()} Evently. Discover your next experience.
        </div>
      </footer>
    </div>
  );
}
