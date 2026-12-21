# Lesson 8: Caching

## The idea
Some answers are slow to produce, but they rarely change (for example, data from another website). **Caching** means:
do the slow work **once**, **save the answer**, and give the saved answer to the next visitors.

## Where the cache lives
| Mode | How | Good for |
|---|---|---|
| **Memory** (default) | Nothing to install | Learning |
| **Redis** | Set `REDIS_URL` (see [Lesson 5](05-background-tasks.md) to install Redis) | Real sites. The cache is shared and you can look inside it |

Other possibilities in Django are files, the database and Memcached. The settings are in `storefront/settings/common.py`, in the `CACHES` part.

## The demo pages (code: `playground/cache_views.py`)
`call_slow_api()` pretends to be a slow website: it waits 2 seconds. Open each page **twice** and notice the time:

| Page | 1st visit | 2nd visit | How it works |
|---|---|---|---|
| <http://127.0.0.1:8000/playground/cache/slow/> | 2 s | **2 s** | No cache. This is the baseline |
| <http://127.0.0.1:8000/playground/cache/low-level/> | 2 s | **instant** | **Low-level cache API**: we call `cache.get(key)` and `cache.set(key, value)` ourselves |
| <http://127.0.0.1:8000/playground/cache/view/> | 2 s | **instant** | **Caching a whole view**: one line, `@method_decorator(cache_page(5 * 60))`, saves the full response for 5 minutes |

The low-level version in 6 lines:
```python
data = cache.get('httpbin_result')       # look in the cache first
if data is None:                         # not there yet
    data = call_slow_api()               # do the slow work
    cache.set('httpbin_result', data)    # save it for next time
```

## Measure the improvement with Locust
With the website running, in a second terminal:
```bash
locust -f locustfiles/cache_demo.py
```
Open <http://localhost:8089>, use **5** users, spawn rate **1**, host `http://127.0.0.1:8000`. Compare the **Median**
of the three rows `1. slow (no cache)`, `2. low-level cache` and `3. cache_page view`.

## Look inside Redis (only if you use Redis)
```bash
redis-cli -n 2 keys "*"      # list what is cached (the cache uses database number 2)
redis-cli -n 2 flushdb       # clear the cache
```
(With Memurai on Windows, use `memurai-cli` instead of `redis-cli`.) After `flushdb`, the low-level page is slow once again.

## Careful!
A cache can show **old** data. Only cache things that can be a few minutes old, and never cache pages that are different for every user.

Next: [Lesson 9: Preparing for production](09-production-prep.md)
