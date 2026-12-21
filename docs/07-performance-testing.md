# Lesson 7: Performance testing (Locust and Silk)

Is your site fast? Do not guess. **Measure.**

- **Locust** pretends to be many visitors at once, so you see how the site copes.
- **Silk** looks **inside** each request: how many database queries, and how long each took.

## Part A: Locust (many fake visitors)

**1. Create 1000 products** (run this **once**):
```bash
python manage.py seed_perf_data
```
It also writes `locustfiles/ids.json` so Locust knows which ids exist.

**2. Start the website with the debug toolbar off** (it slows the site and would spoil the numbers):
```powershell
$env:DISABLE_DEBUG_TOOLBAR = "1"
python manage.py runserver
```
(Mac / Linux: `DISABLE_DEBUG_TOOLBAR=1 python manage.py runserver`)

**3. In a second terminal** (venv active):
```bash
locust -f locustfiles/browse_products.py
```
**4. Open** <http://localhost:8089> and fill in: **Users** `10`, **Spawn rate** `2`, **Host** `http://127.0.0.1:8000`. Click **Start**.

**5.** After 15 seconds click **RESET** (the first requests are always slow, because the server is waking up). Wait one minute, then click **Stop**.

### Reading the table
| Column | Meaning |
|---|---|
| `# Fails` | Requests that failed. It should be 0 |
| `Median (ms)` | The typical wait for a visitor, in milliseconds |
| `95%ile (ms)` | 95 out of 100 visitors waited less than this |
| `RPS` | Requests per second the site handled |

The script `locustfiles/browse_products.py` describes what each fake visitor does: look at products, look at one
product, add to cart. The number after `@task(...)` is how often.

### Stress test
Run it again with **100** and then **300** users. At some point the times climb and failures appear. That is the limit of
your computer and of `runserver`, which is made for development.

## Part B: Silk (look inside)
**1. Turn Silk on and create its tables:**
```powershell
$env:ENABLE_SILK = "1"
python manage.py migrate
python manage.py runserver
```
**2. Open these two pages.** They show the same list of 100 products:
- <http://127.0.0.1:8000/playground/perf/slow-products/>
- <http://127.0.0.1:8000/playground/perf/fast-products/>

**3. Open** <http://127.0.0.1:8000/silk/> and click **Requests**. Compare the **queries** of the two pages:

| Page | Database queries |
|---|---|
| slow-products | **101** |
| fast-products | **1** |

**Why?** In `playground/perf_views.py` the slow page loops over 100 products and, for each one, asks the database for its
collection (100 extra queries). This is the famous **N+1 problem**. The fast page uses `select_related('collection')`, so the database
returns the products and their collections together.

## Speed-up tricks
| Problem | Fix |
|---|---|
| One extra query per row (N+1) | `select_related('x')` for single objects, `prefetch_related('x')` for lists |
| Loading columns you never use | `.only('id', 'title')` or `.values('id', 'title')` |
| Counting | `.count()` or `.exists()` instead of `len(...)` |
| Creating many rows | `bulk_create([...])` instead of a loop with `.save()` |
| Slow answers that rarely change | Caching (Lesson 8) |

## A very important lesson
**Measuring tools slow things down.** On one Windows PC, a test with Silk turned on had a typical wait of about **6 seconds**, and with
Silk off it was about **0.3 seconds**. So: use Silk to **look inside**, and turn it off (and the debug toolbar too) for load tests.
After each improvement, run the **same** Locust test again and compare the numbers.

Next: [Lesson 8: Caching](08-caching.md)
