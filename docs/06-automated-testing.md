# Lesson 6: Automated testing (pytest)

## Why test?
When you change code, how do you know you did not break something? You could click through the whole site by hand
every time. A **test** is a small program that does the clicking for you in a fraction of a second.

## Run the tests
```bash
pytest
```
You should see something like `17 passed, 1 skipped`. A dot (`.`) is a passed test, `s` is a skipped one, and `F` is a failure.

Useful variations:
```bash
pytest -v                                  # show the name of every test
pytest store/tests/test_collections.py     # one file
pytest -k "Cart"                           # only tests with "Cart" in the name
```
Tests use a **temporary database**, so your real data is never touched.

## How a test is written: Arrange, Act, Assert
```python
def test_if_collection_exists_returns_200(self, api_client):
    collection = baker.make(Collection)                              # 1. ARRANGE: prepare data
    response = api_client.get(f'/store/collections/{collection.id}/')  # 2. ACT: call the API
    assert response.status_code == status.HTTP_200_OK               # 3. ASSERT: check the result
```
## The tools
| Tool | Job |
|---|---|
| `pytest` | Finds and runs the tests (files named `test_*.py`) |
| `pytest-django` | Lets pytest use Django and the temporary database (`@pytest.mark.django_db`) |
| `model_bakery` (`baker.make`) | Creates fake database objects in one line |
| **Fixtures** (`store/tests/conftest.py`) | Reusable helpers. `api_client` is a fake browser. `authenticate()` logs in a fake user (`is_staff=True` for an admin) |

## What is tested here (all in `store/tests/`)
- **Collections:** anonymous user gets 401, normal user gets 403, bad data gets 400, good data gets 201, a missing one gets 404.
- **Products:** everyone can list, only admins can create, reviews can be added.
- **Cart and orders:** quantities add up, bad products are rejected, an order empties the cart, an empty cart cannot be ordered.

One test is marked `@pytest.mark.skip`. It shows how to skip a test on purpose.

## Run and debug tests in VS Code
1. Click the **Testing** icon (a flask) on the left. If it asks, choose **Configure Python Tests**, then **pytest**, then the project folder.
2. You see all tests with a play button next to each. Click one to run it.
3. To **debug**, click in the grey margin next to a line of code to set a red dot (breakpoint), then right-click the test and choose **Debug Test**.

(Menu names can change a little between VS Code versions.)

## Exercise
Write a test that checks `GET /store/products/` returns `200` and `count` equals the number of products you made with
`baker.make(Product, _quantity=3)`. Copy the style of `store/tests/test_products.py`.

## Automatic testing on GitHub
The file `.github/workflows/tests.yml` tells GitHub to run `pytest` every time you push code. The green badge at the top of the README shows the result.

Next: [Lesson 7: Performance testing](07-performance-testing.md)
