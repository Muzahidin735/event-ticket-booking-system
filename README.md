# Event Ticket Booking System

A full-stack event ticket booking application built with **Django REST Framework, PostgreSQL, React, and Tailwind CSS**. Users can explore upcoming events, search and filter events, book tickets, and manage their bookings. Administrators can manage events, update ticket availability, and oversee event information.

## Features

### Authentication and Authorization
- User registration and login.
- JWT-based authentication using access and refresh tokens.
- Automatic access-token refreshing on expiration.
- Protected routes for authenticated users.
- Role-based access for administrators.

### Event Management
- Browse upcoming events.
- Search events by name, venue, and category.
- Filter events by date range and ticket price.
- View event details, ticket prices, and available seats.
- Administrators can create, update, and delete events.
- Administrators can add seats to existing events.
- Prevent deletion of events associated with bookings.

### Ticket Booking
- Book one or multiple tickets for an event.
- Automatically calculate the total booking price.
- Update available seats after successful bookings.
- Prevent bookings for past events.
- Prevent bookings when insufficient seats are available.
- Protect against overselling through database transactions and row-level locking.

### Booking Management
- View personal booking history.
- Cancel bookings before the event starts.
- Restore ticket availability after successful cancellation.
- Prevent duplicate cancellations.
- Restrict cancellation to the booking owner.
- Preserve cancelled bookings in booking history.

### User Interface
- Responsive React application.
- Login and registration pages.
- Event discovery dashboard.
- Search and filtering interface.
- My Bookings page.
- Administrator event management dashboard.
- Loading indicators, error handling, and success notifications.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, JavaScript, Tailwind CSS |
| Build Tool | Vite |
| Routing | React Router |
| HTTP Client | Axios |
| Icons | Lucide React |
| Backend | Python, Django |
| API | Django REST Framework |
| Authentication | Simple JWT |
| Database | PostgreSQL |
| Filtering | Django REST Framework filters |
| Testing | Pytest, pytest-django, pytest-cov |
| Version Control | Git and GitHub |

## Project Structure

```text
event-ticket-booking-system/
│
├── backend/
│   ├── accounts/
│   ├── bookings/
│   ├── events/
│   ├── config/
│   ├── .env.example
│   ├── manage.py
│   ├── pytest.ini
│   └── requirements.txt
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── context/
│   │   └── pages/
│   ├── .env.example
│   ├── package.json
│   └── vite.config.js
│
├── prompts/
│
├── screenshots/
│
├── .gitignore
└── README.md
```

## Prerequisites

Install the following before running the application:

- Python 3.10 or later.
- Node.js and npm.
- PostgreSQL.
- Git.

## Getting Started

Follow these instructions to run the application locally.

### 1. Clone the Repository

```bash
git clone https://github.com/Muzahidin735/event-ticket-booking-system.git

cd event-ticket-booking-system
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create and activate a Python virtual environment.

**Windows:**

```cmd
python -m venv .venv
.venv\Scripts\activate
```

**Linux/macOS:**

```bash
python -m venv .venv
source .venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

### 3. Database Configuration

Create a PostgreSQL database and a dedicated database user.

For example, using the PostgreSQL shell:

```sql
CREATE DATABASE event_booking_db;

CREATE USER event_booking_user WITH PASSWORD 'your_password';

GRANT ALL PRIVILEGES ON DATABASE event_booking_db TO event_booking_user;
```

Make sure the database user has the necessary permissions to create and modify tables in the database schema.

### 4. Environment Variables

Create a `.env` file inside the `backend/` directory using `.env.example` as a reference.

Configure the following variables with your local values:

```env
SECRET_KEY=your_django_secret_key
DEBUG=True

DB_NAME=event_booking_db
DB_USER=event_booking_user
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
```

Do not commit your actual `.env` file or expose database credentials.

### 5. Apply Migrations

From the backend directory, run:

```cmd
python manage.py migrate
```

Create an administrator account:

```cmd
python manage.py createsuperuser
```

### 6. Start the Backend Server

```cmd
python manage.py runserver
```

The backend will be available at:

```text
http://127.0.0.1:8000/
```

Django administration:

```text
http://127.0.0.1:8000/admin/
```

### 7. Frontend Setup

Open another terminal and navigate to the frontend directory:

```cmd
cd frontend
```

Install dependencies:

```cmd
npm install
```

Create a `.env` file in the frontend directory using `.env.example`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api
```

Start the development server:

```cmd
npm run dev
```

The frontend will be available at:

```text
http://localhost:5173/
```

Keep both the backend and frontend development servers running while using the application.

## API Documentation

The backend exposes RESTful APIs under the `/api/` prefix.

All protected endpoints require a valid JWT access token in the request header:

```http
Authorization: Bearer <access_token>
```

### Authentication APIs

| Method | Endpoint | Description | Access |
|---|---|---|---|
| POST | `/api/auth/register` | Register a new user | Public |
| POST | `/api/auth/login` | Authenticate a user | Public |
| POST | `/api/auth/token/refresh/` | Refresh access token | Public |
| GET | `/api/auth/me/` | Retrieve current user profile | Authenticated |

### Event APIs

| Method | Endpoint | Description | Access |
|---|---|---|---|
| GET | `/api/events/` | List upcoming events | Authenticated |
| POST | `/api/events/create/` | Create an event | Admin |
| GET | `/api/events/{id}/` | Retrieve event details | Authenticated |
| PUT/PATCH | `/api/events/{id}/` | Update an event | Admin |
| DELETE | `/api/events/{id}/` | Delete an event | Admin |
| POST | `/api/events/{id}/add-seats/` | Add seats to an event | Admin |

The event listing endpoint supports the following query parameters:

| Parameter | Description |
|---|---|
| `search` | Search by event name, venue, or category |
| `start_date` | Filter events from a specified date |
| `end_date` | Filter events until a specified date |
| `min_price` | Minimum ticket price |
| `max_price` | Maximum ticket price |

Example:

```http
GET /api/events/?search=technology&min_price=100&max_price=1000
```

### Booking APIs

| Method | Endpoint | Description | Access |
|---|---|---|---|
| POST | `/api/events/{id}/book/` | Book tickets for an event | Authenticated |
| GET | `/api/bookings/me/` | Retrieve personal bookings | Authenticated |
| POST | `/api/bookings/{id}/cancel/` | Cancel a booking | Booking owner |

Example booking request:

```json
{
    "tickets": 2
}
```

Example add-seats request:

```json
{
    "seats": 50
}
```

## Business Rules and Data Integrity

The application implements the following important business rules:

1. Every event must have a unique event code.
2. Ticket quantities must be integers greater than or equal to one.
3. Users cannot book more tickets than the available seat count.
4. Events that have already started cannot be booked.
5. Successful bookings store the ticket quantity, unit-price snapshot, total price, booking timestamp, and status.
6. Booking creation and seat reduction happen within a database transaction.
7. Event rows are locked during booking operations to prevent concurrent requests from overselling tickets.
8. Only the owner of a booking can cancel it.
9. Bookings cannot be cancelled after the event starts.
10. A booking cannot be cancelled more than once.
11. Successful cancellations restore the corresponding number of available seats.
12. Events with associated bookings cannot be deleted.

## Testing

Backend testing was implemented using Pytest, pytest-django, and pytest-cov.

### Run Backend Tests

From the `backend/` directory with the virtual environment activated:

```cmd
python -m pytest -v
```

### Run Tests with Coverage

```cmd
python -m pytest --cov=accounts --cov=events --cov=bookings --cov-report=term-missing
```

### Backend Test Results

| Metric | Result |
|---|---:|
| Total tests | 82 |
| Passed | 82 |
| Failed | 0 |
| Statements | 884 |
| Coverage | 99% |

The backend test suite covers authentication, event creation and management, search and filtering, booking validation, cancellation, authorization, and concurrent booking behavior.

### Frontend Quality Checks

From the `frontend/` directory:

Run ESLint:

```cmd
npm run lint
```

Create a production build:

```cmd
npm run build
```

**Results:**
- ESLint completed successfully.
- Production build completed successfully.

## Screenshots

Screenshots demonstrating the application's interface and functionality are available in the [`screenshots/`](screenshots/) directory.

These include the event discovery interface, booking functionality, booking history, and administrator functionality.

## My AI Usage

### AI Tools Used

ChatGPT was used as an AI development assistant throughout the development of this project.

### How AI Was Used

AI assistance was used for:

- Planning the application architecture and breaking the assignment into manageable implementation stages.
- Understanding and implementing Django REST Framework APIs.
- Designing database models and relationships.
- Implementing JWT authentication and authorization.
- Developing booking and cancellation workflows.
- Identifying edge cases and implementing validation.
- Writing and debugging automated backend tests.
- Improving test coverage and handling concurrent booking scenarios.
- Building React components and integrating the frontend with backend APIs.
- Debugging frontend integration issues and improving code quality.
- Reviewing project configuration and preparing documentation.

### Reflection

Using AI as a development assistant helped me approach the project in a structured way and identify edge cases that could otherwise be overlooked.

I used AI to understand implementation decisions, troubleshoot errors, explore alternative approaches, and improve the quality of the application. I also tested the implemented functionality myself, verified API behavior, reviewed the application through its frontend, and ran the automated test suite.

The development process helped me strengthen my understanding of full-stack development, REST APIs, database transactions, authentication, testing, and frontend-backend integration.

The AI conversation histories associated with this project are maintained separately in the `prompts/` directory.

## Author

**Muzahidin**

GitHub: [Muzahidin735](https://github.com/Muzahidin735)

Project Repository: [Event Ticket Booking System](https://github.com/Muzahidin735/event-ticket-booking-system)
