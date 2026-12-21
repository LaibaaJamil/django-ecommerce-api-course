# Lesson 9: Preparing for production

"Production" means a **live** website that real people use. It needs different settings than your learning computer.

## 1. Static files (the home page and its style)
CSS, images and JavaScript are **static files**. In development Django serves them for you. On a live site (`DEBUG = False`)
it does not, so we use a small tool called **WhiteNoise**.

- The home page: `core/home_views.py`, `core/home_urls.py`, `core/templates/index.html`
- Its style: `core/static/core/styles.css`
- `STATIC_ROOT` in the settings is the folder where all static files are gathered.

Gather them:
```bash
python manage.py collectstatic
```
A new `static/` folder appears. (It is ignored by Git, because anyone can recreate it.)

## 2. Logging
`print` is not enough on a live site. **Logging** writes messages with a level (`DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`) to the
terminal **and** to a file, `general.log`.

1. Open <http://127.0.0.1:8000/playground/log/> and read the terminal. You see an info message, a warning and an error with its details.
   The `debug` message is hidden, because the default level is `INFO`.
2. Stop the website. Show the debug messages too:
```powershell
$env:DJANGO_LOG_LEVEL = "DEBUG"
python manage.py runserver
```
3. Open the page again. The debug message appears. Read `playground/log_views.py` to see how little code it takes:
```python
logger = logging.getLogger(__name__)
logger.info('Someone opened the log demo page')
```
To go back: `Remove-Item Env:DJANGO_LOG_LEVEL`.

## 3. Different settings for development and production
The settings are a package, `storefront/settings/`:
| File | Used for |
|---|---|
| `common.py` | Everything both sides share |
| `dev.py` | Your computer: `DEBUG = True`, the debug toolbar, optional Silk |
| `prod.py` | A live site: `DEBUG = False`, **secret key from the environment**, allowed host names, no developer tools |

`manage.py` uses `dev` by default. Set the variable `DJANGO_SETTINGS_MODULE=storefront.settings.prod` to use the live settings.

**Secrets never go in the code.** `prod.py` reads them from **environment variables**, and refuses to start if they are missing (on purpose).

## 4. Pretend to be production on your computer
```powershell
$env:DJANGO_SETTINGS_MODULE = "storefront.settings.prod"
$env:SECRET_KEY = "any-long-random-text-for-testing-1234567890"
$env:ALLOWED_HOSTS = "127.0.0.1,localhost"
python manage.py collectstatic
python manage.py runserver
```
Check:
- The home page still has its style (WhiteNoise at work).
- <http://127.0.0.1:8000/silk/> and the debug toolbar are **gone** (404).
- Product pictures from `/media/` do not show. Real servers handle those separately.

Remove the variables when you finish (or just close the terminal):
```powershell
Remove-Item Env:DJANGO_SETTINGS_MODULE, Env:SECRET_KEY, Env:ALLOWED_HOSTS
```

## 5. A real web server (not `runserver`)
`runserver` is for learning only. A live site uses a stronger server.

- **Windows**: use **Waitress** (already in `requirements.txt`). Set the three variables above, then:
```powershell
waitress-serve --listen=127.0.0.1:8001 storefront.wsgi:application
```
Open <http://127.0.0.1:8001/>.
- **Mac / Linux**: you can use **Gunicorn**: `pip install gunicorn`, then `gunicorn storefront.wsgi`. Gunicorn does **not** run on Windows.

Next: [Lesson 10: Put it online for free](10-deploy-free-pythonanywhere.md)
