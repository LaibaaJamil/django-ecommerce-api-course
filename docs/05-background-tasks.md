# Lesson 5: Background tasks (Celery)

## The idea (a restaurant)
Imagine a slow job, like sending 10,000 emails. If the website does it while the user waits, the page freezes.

- The **website** is the waiter. It writes the job on a slip and puts it in a **queue**.
- **Redis** is the spike where the slips wait (it is called a *message broker*).
- The **Celery worker** is the cook. It takes slips from the queue and does the work.

The user gets an instant answer. The slow work happens in the background.

## Where the code is
| File | Job |
|---|---|
| `storefront/celery.py` | Creates the Celery app |
| `storefront/__init__.py` | Loads Celery when Django starts |
| `playground/tasks.py` | The task: `notify_customers` (it pretends to take 10 seconds) |
| `playground/task_views.py` | A page that starts the task with `.delay(...)` |
| `storefront/settings/common.py` | `CELERY_BROKER_URL`, `CELERY_BEAT_SCHEDULE` |

## Mode 1: no Redis (works right now)
Open <http://127.0.0.1:8000/playground/task/>. The page **waits about 10 seconds**, because without Redis the project runs
tasks immediately (`CELERY_TASK_ALWAYS_EAGER`). Good for learning the code, but not what a real site does.

## Mode 2: real background tasks (with Redis)
**1. Install Redis**
- Windows: install **Memurai Developer Edition** (free Redis for Windows) from <https://www.memurai.com/>. It runs as a Windows service.
- Mac: `brew install redis`, then `brew services start redis`
- Linux: `sudo apt install redis-server`

Check it: run `redis-cli ping` (Memurai: `memurai-cli ping`). The answer must be `PONG`.

**2. Tell the project where Redis is.** Do this in **every** terminal you use for the website and the worker:
```powershell
$env:REDIS_URL = "redis://127.0.0.1:6379"
```
(Mac / Linux: `export REDIS_URL=redis://127.0.0.1:6379`)

**3. Use two terminals** (venv active, `REDIS_URL` set in both):

Terminal 1, the website:
```bash
python manage.py runserver
```
Terminal 2, the worker. On Windows you **must** add `--pool=solo`:
```bash
celery -A storefront worker --loglevel=info --pool=solo
```

**4. Test.** Open <http://127.0.0.1:8000/playground/task/>. The page answers **at once**. About 10 seconds later the
worker terminal prints `Emails were successfully sent!`. That is a background task.

## Scheduled tasks (Celery Beat)
Beat is an alarm clock that adds tasks to the queue on a schedule.
1. In `storefront/settings/common.py`, find `CELERY_BEAT_SCHEDULE`. Swap the `crontab(...)` line for `'schedule': 5,` (every 5 seconds).
2. In a **third** terminal (venv active, `REDIS_URL` set): `celery -A storefront beat --loglevel=info`
3. Watch the worker terminal. It runs the task every few seconds.
4. Put the original `crontab` line back when you finish.

## Watching your tasks (Flower)
```bash
celery -A storefront flower
```
Open <http://localhost:5555> to see workers and tasks in a nice dashboard.

Next: [Lesson 6: Automated testing](06-automated-testing.md)
