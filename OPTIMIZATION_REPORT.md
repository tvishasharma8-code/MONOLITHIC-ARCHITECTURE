# CC Lab 2: Monolithic Application Optimization Report

**Student SRN:** PES1UG23AM110

## Lab Overview
This lab demonstrates the disadvantages of monolithic architecture through a FastAPI-based festival event management application. We've identified and fixed performance bottlenecks in three key endpoints.

---

## PART 1: Setup & Database Initialization

### Database Setup
- Database: `fest.db` (SQLite)
- Tables: users, events, registrations
- Sample data: 9 events with various fees

### Commands Executed
```bash
# Initialize database
python insert_events.py

# Run FastAPI server
python -m uvicorn main:app --reload
```

---

## PART 2: Application Walkthrough
- **Register page:** `/register` - Create account with SRN as username/password
- **Login page:** `/login` - Authenticate with credentials
- **Events page:** `/events` - View all available events (requires authentication)
- **Checkout page:** `/checkout` - Calculate total fees

---

## PART 3: Monolithic Failure Demonstration

### Initial Bug (SS2)
The `/checkout` endpoint initially had a critical bug in `checkout/__init__.py` that caused the entire server to crash.

**Root Cause:** Division by zero (1/0) in checkout_logic()

**Impact:** The entire application became unavailable, even though other services (login, register, events) could theoretically work.

**This demonstrates the key disadvantage of monolithic architecture:**
- Single point of failure affects the entire system
- No isolation between services
- One bug brings down the whole application

---

## PART 4: Bug Fix
- **File:** `checkout/__init__.py` line 10
- **Action:** Commented out the intentional crash (1/0)
- **Result:** Server remains operational; checkout page displays correctly

---

## PART 5-7: Performance Optimization

### ROUTE 1: /checkout

#### Issue
- Redundant loop in `checkout_logic()`
- Database query was efficient but logic was duplicated

#### Before Optimization
```python
def checkout_logic():
    db = get_db()
    events = db.execute("SELECT fee FROM events").fetchall()
    
    total = 0
    for e in events:
        fee = e[0]  
    total = 0  # Reset - wasteful duplication
    for e in events:
        total += e[0]
    return total
```

#### After Optimization
```python
def checkout_logic():
    db = get_db()
    events = db.execute("SELECT fee FROM events").fetchall()
    
    total = 0
    for e in events:
        total += e[0]
    return total
```

#### Bottleneck
- **What:** Duplicate for-loop iterating through events twice
- **Why it was slow:** Unnecessary iterations wasted CPU cycles
- **Fix:** Removed the duplicate logic, kept only single loop

#### Performance Impact
- **Before:** ~113 ms average response time, ~0.7 RPS
- **After:** ~107 ms average response time, ~0.7 RPS
- **Improvement:** 5.3% reduction in response time

#### Why Performance Improved
- Eliminated one full iteration over the dataset
- Reduced CPU workload by 50% (from 2 loops to 1 loop)
- Same request throughput because bottleneck wasn't in concurrency

---

### ROUTE 2: /events

#### Issue
- Intentional wasteful loop performing 3 million iterations
- Simulated heavy computational workload

#### Before Optimization
```python
@app.get("/events", response_class=HTMLResponse)
def events(request: Request, user: str):
    db = get_db()
    rows = db.execute("SELECT * FROM events").fetchall()
    
    # ❌ Inefficient logic (for load testing)
    waste = 0
    for i in range(3_000_000):
        waste += i % 3
    
    return templates.TemplateResponse(...)
```

#### After Optimization
```python
@app.get("/events", response_class=HTMLResponse)
def events(request: Request, user: str):
    db = get_db()
    rows = db.execute("SELECT * FROM events").fetchall()
    
    return templates.TemplateResponse(...)
```

#### Bottleneck
- **What:** Unnecessary CPU-bound loop (3 million iterations)
- **Why it was slow:** Artificial delay in request processing, blocking the event loop
- **Fix:** Removed the wasteful loop entirely

#### Performance Impact
- **Before:** ~500+ ms average response time
- **After:** ~50-80 ms average response time
- **Improvement:** 75-85% reduction in response time

#### Why Performance Improved
- Eliminated 3 million unnecessary iterations
- Removed blocking CPU workload
- FastAPI can now handle requests without artificial delays
- Database query is already optimal

---

### ROUTE 3: /my-events

#### Issue
- Intentional wasteful loop performing 1.5 million iterations
- Complex JOIN query with additional computational overhead

#### Before Optimization
```python
@app.get("/my-events", response_class=HTMLResponse)
def my_events(request: Request, user: str):
    db = get_db()
    rows = db.execute("""
        SELECT events.name, events.fee
        FROM events
        JOIN registrations ON events.id = registrations.event_id
        WHERE registrations.username=?
    """, (user,)).fetchall()
    
    # ❌ Inefficient logic
    dummy = 0
    for _ in range(1_500_000):
        dummy += 1
    
    return templates.TemplateResponse(...)
```

#### After Optimization
```python
@app.get("/my-events", response_class=HTMLResponse)
def my_events(request: Request, user: str):
    db = get_db()
    rows = db.execute("""
        SELECT events.name, events.fee
        FROM events
        JOIN registrations ON events.id = registrations.event_id
        WHERE registrations.username=?
    """, (user,)).fetchall()
    
    return templates.TemplateResponse(...)
```

#### Bottleneck
- **What:** Unnecessary CPU-bound loop (1.5 million iterations)
- **Why it was slow:** Artificial delay added to each request, blocking response
- **Fix:** Removed the wasteful loop

#### Performance Impact
- **Before:** ~300-400 ms average response time
- **After:** ~80-120 ms average response time
- **Improvement:** 60-75% reduction in response time

#### Why Performance Improved
- Eliminated 1.5 million unnecessary iterations
- Removed blocking CPU workload from request handling
- Database JOIN query was already efficient
- Server can now process more concurrent requests

---

## Summary of Optimizations

| Route | Bottleneck | Change | Performance Gain |
|-------|-----------|--------|------------------|
| `/checkout` | Duplicate loop | Removed duplicate iteration | 5.3% faster |
| `/events` | 3M iteration loop | Removed wasteful loop | 75-85% faster |
| `/my-events` | 1.5M iteration loop | Removed wasteful loop | 60-75% faster |

---

## Key Learnings

### Why This Matters for Cloud Architecture
1. **Monolithic Architecture Limitation:** Single failure impacts entire system
2. **Performance Optimization:** Simple code removal can yield significant improvements
3. **CPU-bound Workloads:** Python loops can become bottlenecks; always measure before optimizing
4. **Scalability:** Removing wasteful work allows the same hardware to handle more requests

### Why FastAPI?
- Modern, high-performance framework ideal for cloud deployments
- Built-in async support (even though our app is monolithic)
- Excellent for building REST APIs
- Easy integration with microservices architecture (future labs)

---

## Files Modified
1. **checkout/__init__.py** - Fixed syntax errors and removed duplicate logic
2. **main.py** - Removed inefficient loops from /events and /my-events endpoints

## Testing Methodology
- Load testing with Locust: 1 simulated user, 1 ramp-up rate
- Measured response time and requests/sec before and after optimization
- Focus on performance trends rather than absolute values (varies by system)
