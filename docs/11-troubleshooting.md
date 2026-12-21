# Lesson 11: Fixing common errors

Read the **last 3 lines** of an error. They usually tell you the problem.

| You see | Why | Fix |
|---|---|---|
| `python is not recognized` | Python is not on the PATH | Reinstall Python and tick **Add python.exe to PATH**. On Windows, try `py` instead of `python` |
| `running scripts is disabled on this system` (when activating the venv) | PowerShell blocks scripts | Run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned`, then activate again |
| `ModuleNotFoundError: No module named ...` | The venv is not active, or packages are not installed | Activate the venv (the prompt starts with `(venv)`), then `pip install -r requirements.txt` |
| `no such table: ...` | The database is not built | `python manage.py migrate` |
| `Error: That port is already in use` | A website is already running | Stop it with Ctrl+C, or use `python manage.py runserver 8001` |
| `401 Unauthorized` | You did not send the token | Add the header `Authorization: JWT <token>` (the word is `JWT`, not `Bearer`) |
| `403 Forbidden` | You are logged in, but not allowed | You need an admin account for that action |
| `KeyError: 'SECRET_KEY'` | You use the production settings without the variables | Set `SECRET_KEY` and `ALLOWED_HOSTS` (Lesson 9) |
| The page has no style in production mode | Static files not collected | `python manage.py collectstatic` |
| Celery: `Connection refused` | Redis is not running, or `REDIS_URL` is not set in **that** terminal | Start Redis and set `REDIS_URL` in the terminal of the website and of the worker |
| Celery on Windows: strange errors when running tasks | Wrong pool | Add `--pool=solo` to the worker command |
| Locust: `No User class found!` | The Locust file is empty or was not saved | Check the file has code, and save it |
| Locust shows many failures with `400` | It asks for ids that do not exist | Delete `db.sqlite3`, then run `migrate`, `seed_db` and `seed_perf_data` again |
| Everything is very slow | Silk or the debug toolbar is on | Turn them off for speed tests (Lesson 7) |
| Image upload gives `400` | The file is too big or is not a real image | Use a picture under 50 KB (Lesson 3) |

## Start again from zero
If your data gets messy, stop the website, delete the file `db.sqlite3`, and run:
```bash
python manage.py migrate
python manage.py seed_db
python manage.py createsuperuser
```
