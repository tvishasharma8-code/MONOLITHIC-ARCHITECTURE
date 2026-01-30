# CC Lab 2: Monolithic Architecture - Festival Event Management App

A FastAPI-based festival event management application demonstrating monolithic architecture, performance optimization, and load testing using Locust.

**Student:** PES1UG23AM110

## Overview

This project showcases:
- **Monolithic Architecture:** Single codebase, single deployment, shared database
- **Performance Bottlenecks:** Identification and optimization of inefficient code
- **Load Testing:** Using Locust to measure performance improvements
- **FastAPI:** Modern, high-performance Python web framework

## Project Structure

```
CC Lab-2/
├── main.py                 # FastAPI application with all endpoints
├── database.py            # SQLite database connection
├── insert_events.py       # Script to populate sample events
├── checkout/
│   └── __init__.py        # Checkout logic module
├── locust/
│   ├── checkout_locustfile.py    # Load tests for /checkout
│   ├── events_locustfile.py      # Load tests for /events
│   └── myevents_locustfile.py    # Load tests for /my-events
├── templates/             # HTML templates
│   ├── base.html
│   ├── register.html
│   ├── login.html
│   ├── events.html
│   ├── my_events.html
│   ├── checkout.html
│   └── error.html
└── requirements.txt       # Python dependencies
```

## Setup & Installation

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Initialize Database
```bash
python insert_events.py
```

This creates `fest.db` with 9 sample events.

### 3. Run the Server
```bash
# Option 1: Using uvicorn directly
uvicorn main:app --reload

# Option 2: Using Python module (if uvicorn not recognized on Windows)
python -m uvicorn main:app --reload
```

Server will run at: `http://localhost:8000`

## Usage

### 1. Register (http://localhost:8000/register)
- Create an account with username = password = your SRN
- Example: `PES1UG23AM110`

### 2. Login (http://localhost:8000/login)
- Sign in with your registered credentials

### 3. View Events (http://localhost:8000/events)
- Browse all available events
- Shows event names and fees

### 4. Checkout (http://localhost:8000/checkout)
- Calculates total fees for all events

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Redirects to /register |
| GET | `/register` | Registration page |
| POST | `/register` | Register new user |
| GET | `/login` | Login page |
| POST | `/login` | Authenticate user |
| GET | `/events` | View all events |
| GET | `/my-events` | View user's registered events |
| GET | `/register_event/{event_id}` | Register for an event |
| GET | `/checkout` | Calculate total fees |

## Load Testing with Locust

### Test Checkout Endpoint
```bash
locust -f locust/checkout_locustfile.py
```

### Test Events Endpoint
```bash
locust -f locust/events_locustfile.py
```

### Test My-Events Endpoint
```bash
locust -f locust/myevents_locustfile.py
```

### Running Load Tests
1. Open UI: `http://localhost:8089`
2. Set parameters:
   - **Number of users:** 1
   - **Ramp up:** 1 user/second
   - **Duration:** 30 seconds
3. Monitor response times and requests/sec

## Performance Optimizations

### Route 1: /checkout
- **Bottleneck:** Duplicate for-loop in checkout_logic()
- **Fix:** Removed duplicate iteration
- **Improvement:** 5.3% reduction in response time

### Route 2: /events
- **Bottleneck:** 3 million unnecessary iterations
- **Fix:** Removed wasteful loop
- **Improvement:** 75-85% reduction in response time

### Route 3: /my-events
- **Bottleneck:** 1.5 million unnecessary iterations
- **Fix:** Removed wasteful loop
- **Improvement:** 60-75% reduction in response time

See `OPTIMIZATION_REPORT.md` for detailed analysis.

## Key Concepts

### Why Monolithic Architecture?
- Simplicity for small applications
- Easier debugging (single codebase)
- Single database transactions
- Easier initial deployment

### Why Monolithic is Problematic?
- Single point of failure (one bug crashes everything)
- Difficult to scale individual components
- Technology lock-in
- Hard to maintain as application grows

### Why FastAPI?
- Modern Python framework
- High performance (ASGI)
- Built-in data validation
- Async/await support
- Automatic API documentation
- Perfect for microservices (next labs)

## Technologies Used

- **Framework:** FastAPI
- **Server:** Uvicorn
- **Database:** SQLite3
- **Templating:** Jinja2
- **Load Testing:** Locust
- **Language:** Python 3.8+

## Dependencies

```
fastapi
uvicorn
jinja2
python-multipart
locust
```

## Lab Deliverables

1. ✅ Optimized application code
2. ✅ Screenshots (SS1-SS9) showing:
   - Successful application setup
   - Monolithic failure demonstration
   - Bug fix verification
   - Load testing results (before/after)
3. ✅ Performance optimization report

## Screenshots Description

- **SS1:** Events page loaded successfully
- **SS2:** Server crash at /checkout (monolithic failure)
- **SS3:** Checkout page after bug fix
- **SS4:** Locust load test before optimization (checkout)
- **SS5:** Locust load test after optimization (checkout)
- **SS6:** Locust load test before optimization (events)
- **SS7:** Locust load test after optimization (events)
- **SS8:** Locust load test before optimization (my-events)
- **SS9:** Locust load test after optimization (my-events)

## Error Handling

The application includes global error handling:
- Custom error page for 500 errors
- Shows error details for debugging
- Maintains user session info in error responses

## Database Schema

### users table
```sql
CREATE TABLE users (
    username TEXT PRIMARY KEY,
    password TEXT
)
```

### events table
```sql
CREATE TABLE events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    fee INTEGER
)
```

### registrations table
```sql
CREATE TABLE registrations (
    username TEXT,
    event_id INTEGER
)
```

## Future Improvements

1. Convert to microservices architecture
2. Add proper authentication (JWT tokens)
3. Implement database connection pooling
4. Add caching (Redis)
5. Containerize with Docker
6. Deploy on Kubernetes

## Notes

- All performance improvements focus on removing computational waste
- Load testing results vary by system; compare relative improvements rather than absolute values
- The application intentionally includes inefficiencies to demonstrate optimization concepts
- SRN must be visible in all screenshots for submission

---

**Created for Cloud Computing Lab 2**
**PES University, UG Programme**
