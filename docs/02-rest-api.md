# Lesson 2: The store API

## The big idea: 4 files work together
Every feature of the store is built from the same four pieces, all inside the `store/` folder:

| File | Job (simple words) |
|---|---|
| `models.py` | **What we store.** Each class is a database table (Product, Cart, Order...). |
| `serializers.py` | **Translator.** Turns database rows into JSON text for the user, and checks the JSON the user sends back. |
| `views.py` | **The brain.** Decides what happens for each request and who is allowed to do it. |
| `urls.py` | **The map.** Connects an address like `/store/products/` to a view. |

Follow one request: `GET /store/products/` goes to **urls.py**, which finds **ProductViewSet** in `views.py`,
which loads rows from the **Product** model and uses **ProductSerializer** to turn them into JSON.

## All endpoints
| Address | Who can use it | What it does |
|---|---|---|
| `GET /store/products/` | everyone | List products (10 per page, with `search`, `ordering`, `collection_id`, `unit_price__gt` / `__lt`) |
| `POST /store/products/` | admin only | Create a product |
| `GET /store/products/<id>/` | everyone | One product (with its images) |
| `GET, POST /store/products/<id>/reviews/` | everyone | Read or add reviews of a product (a **nested route**) |
| `GET /store/products/<id>/images/` | everyone | Pictures of a product |
| `POST /store/products/<id>/images/` | admin only | Upload a picture (see Lesson 3) |
| `GET /store/collections/` | everyone | Product groups. Only admins can change them |
| `POST /store/carts/` | everyone | Make a new shopping cart (its id is a long random code) |
| `POST /store/carts/<cart_id>/items/` | everyone | Add a product (adding the same one again adds the quantity) |
| `PATCH, DELETE /store/carts/<cart_id>/items/<item_id>/` | everyone | Change the quantity or remove an item |
| `POST /store/orders/` | logged-in users | Turn a cart into an order: `{"cart_id": "<cart id>"}` |
| `GET /store/orders/` | logged-in users | Your own orders (the admin sees all) |
| `PATCH, DELETE /store/orders/<id>/` | admin only | Change payment status or delete |
| `GET, PUT /store/customers/me/` | logged-in users | Your own profile |
| `GET /store/customers/` | admin only | All customers |
| `GET /store/customers/<id>/history/` | users with the `view_history` permission | A demo of a custom permission |
| `POST /auth/users/` | everyone | Register (a Customer profile is created automatically) |
| `POST /auth/jwt/create/` | everyone | Log in and get a token |

## Try the shopping flow
Use Postman, or the PowerShell commands from [Lesson 1](01-run-and-explore.md):

1. `POST /store/carts/` with body `{}`. Copy the `id` from the answer.
2. `POST /store/carts/<id>/items/` with `{"product_id": 1, "quantity": 2}`.
3. `GET /store/carts/<id>/`. You see the items and the total price.
4. Log in as `ali` (Lesson 1) and `POST /store/orders/` with `{"cart_id": "<id>"}`.
5. `GET /store/carts/<id>/` again. The cart is gone, because it became an order.

## Ideas worth understanding
- **ViewSet and Router.** A `ModelViewSet` gives you list, create, read, update and delete in a few lines. The router
  builds the addresses for you. See [how the code grows](02b-how-the-code-grows.md) for the long way to write the same thing.
- **Nested routers.** `/products/1/reviews/` means "reviews that belong to product 1". The product id from the address
  is used to filter the reviews and to attach new ones.
- **Permissions.** `IsAdminOrReadOnly` (in `store/permissions.py`) lets everyone read but only staff write.
- **Signals.** When a new user is created, a signal creates their Customer profile (`store/signals/handlers.py`).
- **Transactions.** Creating an order saves the order, copies the cart items, and deletes the cart
  inside `transaction.atomic()`. Either everything is saved or nothing is.
- **Validation.** Try adding a product id that does not exist to a cart. You get a clear error message (HTTP 400).

## Exercise
Add a new field `sku` (a short product code) to the `Product` model. Hint: edit `store/models.py`, run
`python manage.py makemigrations` and `python manage.py migrate`, then add `'sku'` to `fields` in `ProductSerializer`.

Next: [Lesson 3: Uploading files](03-uploading-files.md)
