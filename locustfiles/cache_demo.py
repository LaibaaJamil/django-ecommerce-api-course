from locust import HttpUser, between, task


class CacheUser(HttpUser):
    wait_time = between(1, 2)

    @task
    def slow(self):
        self.client.get('/playground/cache/slow/', name='1. slow (no cache)')

    @task
    def low_level(self):
        self.client.get('/playground/cache/low-level/', name='2. low-level cache')

    @task
    def cached_view(self):
        self.client.get('/playground/cache/view/', name='3. cache_page view')
