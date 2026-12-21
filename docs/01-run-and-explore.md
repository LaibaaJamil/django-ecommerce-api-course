# Lesson 1: Run the project and explore it

Follow the **Quick start** in the [README](../README.md) first. When the website is running, come back here.

## Look around in the browser
| Address | What you see |
|---|---|
| <http://127.0.0.1:8000/> | The home page |
| <http://127.0.0.1:8000/store/> | The API "menu": a list of all endpoints |
| <http://127.0.0.1:8000/store/products/> | Products, 10 per page |
| <http://127.0.0.1:8000/store/products/?search=rice> | Search |
| <http://127.0.0.1:8000/store/products/?ordering=-unit_price> | Most expensive first |
| <http://127.0.0.1:8000/store/products/?collection_id=1&unit_price__gt=6> | Filter |
| <http://127.0.0.1:8000/admin/> | Admin panel |

Click around the admin panel: products, collections, customers and orders were created by `seed_db`.

## Log in (get a token)
Some endpoints need you to be logged in. This API uses **JWT tokens**: you send your username and password once,
you get a long "pass" back, and you show that pass on later requests.

In a **second** terminal (keep the website running in the first one), activate the venv again, then run:

```powershell
$login = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/auth/jwt/create/ -ContentType "application/json" -Body '{"username":"ali","password":"Test@12345"}'
$token = $login.access
Invoke-RestMethod -Uri http://127.0.0.1:8000/store/orders/ -Headers @{Authorization = "JWT $token"}
```
You see the orders of `ali`. Each customer sees **only their own** orders. The admin sees all of them.

Mac / Linux (curl):
```bash
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/auth/jwt/create/ -H "Content-Type: application/json" \
  -d '{"username":"ali","password":"Test@12345"}' | python3 -c "import sys, json; print(json.load(sys.stdin)['access'])")
curl http://127.0.0.1:8000/store/orders/ -H "Authorization: JWT $TOKEN"
```
The header word is `JWT` (not `Bearer`).

Prefer clicking? Install the free app **Postman**. Make the same requests, and put `Authorization: JWT <token>` in *Headers*.

## Stop the website
Press **Ctrl+C** in its terminal.

Next: [Lesson 2: The store API](02-rest-api.md)
