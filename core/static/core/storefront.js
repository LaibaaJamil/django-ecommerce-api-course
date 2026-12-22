(() => {
    const API = '/store';
    const TOKEN_KEY = 'storefront_access_token';
    const CART_KEY = 'storefront_cart_id';
    const state = {
        search: '',
        collection: '',
        ordering: '',
        nextPage: null,
        products: [],
        collections: [],
        catalogRequest: 0,
        accessToken: sessionStorage.getItem(TOKEN_KEY) || '',
        toastTimer: null,
    };

    const elements = {
        search: document.querySelector('#search'),
        searchForm: document.querySelector('#search-form'),
        sort: document.querySelector('#sort'),
        categories: document.querySelector('#categories'),
        featuredCollections: document.querySelector('#featured-collections'),
        grid: document.querySelector('#product-grid'),
        resultCount: document.querySelector('#result-count'),
        allCount: document.querySelector('#all-count'),
        loadMore: document.querySelector('#load-more'),
        apiNote: document.querySelector('#api-note'),
        accountButton: document.querySelector('#account-button'),
        accountLabel: document.querySelector('#account-label'),
        authModal: document.querySelector('#auth-modal'),
        authForm: document.querySelector('#auth-form'),
        authError: document.querySelector('#auth-error'),
        authSubmit: document.querySelector('#auth-submit'),
        authTitle: document.querySelector('#auth-title'),
        authDescription: document.querySelector('#auth-description'),
        nameFields: document.querySelector('#name-fields'),
        usernameField: document.querySelector('#username-field'),
        identityLabel: document.querySelector('#identity-label'),
        identityInput: document.querySelector('#identity'),
        emailField: document.querySelector('#email-field'),
        emailInput: document.querySelector('#auth-email'),
        bagButton: document.querySelector('#bag-button'),
        bagCount: document.querySelector('#bag-count'),
        bagModal: document.querySelector('#bag-modal'),
        bagItems: document.querySelector('#bag-items'),
        bagSubtotal: document.querySelector('#bag-subtotal'),
        checkoutButton: document.querySelector('#checkout-button'),
        checkoutError: document.querySelector('#checkout-error'),
        toast: document.querySelector('#toast'),
    };

    const currency = new Intl.NumberFormat(undefined, { style: 'currency', currency: 'USD' });
    const escapeHTML = (value) => String(value ?? '').replace(/[&<>"']/g, (char) => ({
        '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
    })[char]);

    async function request(url, options = {}) {
        const headers = new Headers(options.headers || {});
        if (options.body && !(options.body instanceof FormData)) {
            headers.set('Content-Type', 'application/json');
        }
        if (state.accessToken) headers.set('Authorization', `JWT ${state.accessToken}`);
        const response = await fetch(url, { ...options, headers });
        if (!response.ok) {
            const data = await response.json().catch(() => ({}));
            const detail = data.detail || data.non_field_errors?.[0]
                || Object.values(data).flat().find((message) => typeof message === 'string');
            const error = new Error(detail || `Request failed (${response.status}). Please try again.`);
            error.status = response.status;
            throw error;
        }
        if (response.status === 204) return null;
        return response.json();
    }

    function showToast(message) {
        elements.toast.textContent = message;
        elements.toast.classList.add('is-visible');
        window.clearTimeout(state.toastTimer);
        state.toastTimer = window.setTimeout(() => elements.toast.classList.remove('is-visible'), 2600);
    }

    function setError(element, message = '') {
        element.textContent = message;
        element.hidden = !message;
    }

    function resultArray(data) {
        return Array.isArray(data) ? data : (data.results || []);
    }

    function setLoading() {
        elements.grid.setAttribute('aria-busy', 'true');
        elements.grid.innerHTML = '<div class="loading-card"><span class="loader"></span><span>Loading products…</span></div>';
    }

    function productImage(product) {
        const image = product.images?.[0]?.image;
        if (!image) return '';
        return image.startsWith('http') ? image : `${window.location.origin}${image.startsWith('/') ? '' : '/'}${image}`;
    }

    function renderProduct(product) {
        const image = productImage(product);
        const category = state.collections.find((item) => item.id === product.collection)?.title || 'Everyday essential';
        const categoryClass = category.toLowerCase().replace(/[^a-z0-9]+/g, '-');
        const imageMarkup = image
            ? `<img src="${escapeHTML(image)}" alt="${escapeHTML(product.title)}" loading="lazy" onerror="this.remove()">`
            : `<span class="product-art product-art--${categoryClass}" aria-hidden="true">
                <span class="product-art-label">${escapeHTML(category)}</span>
                <span class="product-art-mark">${escapeHTML(product.title.trim().charAt(0).toUpperCase())}</span>
            </span>`;
        return `<article class="product-card">
            <div class="product-visual">${imageMarkup}<span class="product-tag">${escapeHTML(category)}</span>
                <button class="add-button" type="button" data-add="${escapeHTML(product.id)}" aria-label="Add ${escapeHTML(product.title)} to bag">+</button>
            </div>
            <div class="product-meta"><div><h3 class="product-name">${escapeHTML(product.title)}</h3><p class="product-category">${escapeHTML(category)}</p></div>
                <span class="product-price">${currency.format(Number(product.unit_price))}</span>
            </div>
        </article>`;
    }

    function productQuery(url = `${API}/products/`) {
        const query = new URLSearchParams();
        if (state.search) query.set('search', state.search);
        if (state.collection) query.set('collection_id', state.collection);
        if (state.ordering) query.set('ordering', state.ordering);
        return `${url}${url.includes('?') ? '&' : '?'}${query.toString()}`;
    }

    async function loadProducts({ append = false, url = '' } = {}) {
        const requestId = ++state.catalogRequest;
        if (!append) {
            state.products = [];
            setLoading();
        }
        try {
            const data = await request(url || productQuery());
            if (requestId !== state.catalogRequest) return;
            const results = resultArray(data);
            state.products = append ? [...state.products, ...results] : results;
            state.nextPage = data.next || null;
            elements.grid.innerHTML = state.products.map(renderProduct).join('')
                || '<div class="empty-state">No products match these filters.</div>';
            elements.grid.setAttribute('aria-busy', 'false');
            elements.resultCount.textContent = data.count === undefined
                ? `${state.products.length} products`
                : `${data.count} ${data.count === 1 ? 'product' : 'products'}`;
            elements.loadMore.hidden = !state.nextPage;
            elements.apiNote.hidden = true;
        } catch (error) {
            if (requestId !== state.catalogRequest) return;
            elements.grid.setAttribute('aria-busy', 'false');
            elements.grid.innerHTML = `<div class="error-state">We couldn’t load products. ${escapeHTML(error.message)}<button type="button" id="retry-products">Try again</button></div>`;
            elements.resultCount.textContent = '';
            elements.loadMore.hidden = true;
            document.querySelector('#retry-products')?.addEventListener('click', () => loadProducts());
        }
    }

    async function loadCollections() {
        try {
            state.collections = resultArray(await request(`${API}/collections/`));
            elements.featuredCollections.replaceChildren();
            elements.allCount.textContent = state.collections.reduce((sum, item) => sum + Number(item.products_count || 0), 0) || '';
            if (!state.collections.length) {
                const message = document.createElement('span');
                message.className = 'department-error';
                message.textContent = 'No departments available.';
                elements.featuredCollections.append(message);
                return;
            }
            for (const collection of state.collections) {
                const department = document.createElement('button');
                department.type = 'button';
                department.className = 'department-card';
                department.dataset.collection = collection.id;
                department.innerHTML = `<span class="department-count">${Number(collection.products_count || 0)} products</span>
                    <span class="department-name">${escapeHTML(collection.title)}</span>
                    <span class="department-arrow" aria-hidden="true">↗</span>`;
                elements.featuredCollections.append(department);

                const button = document.createElement('button');
                button.type = 'button';
                button.className = 'category-chip';
                button.dataset.collection = collection.id;
                button.textContent = collection.title;
                if (collection.products_count) {
                    const count = document.createElement('span');
                    count.textContent = collection.products_count;
                    button.append(' ', count);
                }
                elements.categories.append(button);
            }
        } catch {
            elements.featuredCollections.replaceChildren();
            const message = document.createElement('span');
            message.className = 'department-error';
            message.textContent = 'Departments are unavailable right now.';
            elements.featuredCollections.append(message);
            elements.apiNote.hidden = false;
            elements.apiNote.textContent = 'Collection filters are unavailable; you can still browse all products.';
        }
    }

    function cartId() {
        return localStorage.getItem(CART_KEY);
    }

    async function getOrCreateCart() {
        let id = cartId();
        if (!id) {
            const cart = await request(`${API}/carts/`, { method: 'POST', body: '{}' });
            id = cart.id;
            localStorage.setItem(CART_KEY, id);
        }
        return id;
    }

    async function loadCart() {
        const id = cartId();
        if (!id) {
            renderCart({ items: [], total_price: 0 });
            return;
        }
        try {
            renderCart(await request(`${API}/carts/${encodeURIComponent(id)}/`));
        } catch (error) {
            if (error.status === 404) {
                localStorage.removeItem(CART_KEY);
                renderCart({ items: [], total_price: 0 });
                return;
            }
            showToast(error.message);
        }
    }

    function renderCart(cart) {
        const items = cart.items || [];
        const totalItems = items.reduce((total, item) => total + Number(item.quantity), 0);
        elements.bagCount.textContent = totalItems;
        elements.bagButton.setAttribute('aria-label', `Open shopping bag, ${totalItems} ${totalItems === 1 ? 'item' : 'items'}`);
        elements.bagSubtotal.textContent = currency.format(Number(cart.total_price || 0));
        elements.checkoutButton.disabled = items.length === 0;
        elements.bagItems.innerHTML = items.length ? items.map((item) => `<article class="bag-line">
            <div class="bag-thumb" aria-hidden="true">${escapeHTML(item.product.title.slice(0, 1))}</div>
            <div><h3>${escapeHTML(item.product.title)}</h3><p>${currency.format(Number(item.product.unit_price))} · Qty ${Number(item.quantity)}</p>
                <button type="button" data-remove="${escapeHTML(item.id)}">Remove</button></div>
            <strong>${currency.format(Number(item.total_price))}</strong>
        </article>`).join('') : '<p class="bag-empty">Your bag is empty.</p>';
    }

    async function addToCart(productId, button) {
        button.disabled = true;
        try {
            const id = await getOrCreateCart();
            await request(`${API}/carts/${encodeURIComponent(id)}/items/`, {
                method: 'POST',
                body: JSON.stringify({ product_id: Number(productId), quantity: 1 }),
            });
            await loadCart();
            showToast('Added to bag.');
        } catch (error) {
            showToast(error.message);
        } finally {
            button.disabled = false;
        }
    }

    function setAuthMode(mode) {
        const registering = mode === 'register';
        document.querySelectorAll('.auth-tab').forEach((tab) => {
            const active = tab.dataset.mode === mode;
            tab.classList.toggle('is-active', active);
            tab.setAttribute('aria-selected', String(active));
        });
        elements.authTitle.textContent = registering ? 'Create your account' : 'Sign in';
        elements.authDescription.textContent = registering
            ? 'Create an account to continue to checkout.'
            : 'Sign in to continue to checkout.';
        elements.nameFields.hidden = !registering;
        elements.usernameField.hidden = !registering;
        elements.identityLabel.hidden = registering;
        elements.identityInput.required = !registering;
        elements.emailField.hidden = !registering;
        elements.emailInput.required = registering;
        elements.authForm.elements.username.required = registering;
        elements.authSubmit.innerHTML = registering ? 'Create account <span aria-hidden="true">→</span>' : 'Sign in <span aria-hidden="true">→</span>';
        elements.authForm.elements.password.autocomplete = registering ? 'new-password' : 'current-password';
        elements.authError.hidden = true;
        elements.authModal.dataset.mode = mode;
    }

    async function submitAuth(event) {
        event.preventDefault();
        setError(elements.authError);
        const form = new FormData(elements.authForm);
        const mode = elements.authModal.dataset.mode;
        const email = String(form.get('email') || '').trim();
        const password = String(form.get('password'));
        const username = mode === 'register'
            ? String(form.get('username')).trim()
            : String(form.get('identity')).trim();
        elements.authSubmit.disabled = true;
        try {
            if (mode === 'register') {
                await request('/auth/users/', {
                    method: 'POST',
                    body: JSON.stringify({
                        username,
                        email,
                        password,
                        first_name: form.get('first_name'),
                        last_name: form.get('last_name'),
                    }),
                });
            }
            const result = await request('/auth/jwt/create/', {
                method: 'POST',
                body: JSON.stringify({ username, password }),
            });
            state.accessToken = result.access;
            sessionStorage.setItem(TOKEN_KEY, state.accessToken);
            const user = await request('/auth/users/me/');
            elements.accountLabel.textContent = user.first_name || user.username || 'My account';
            elements.authModal.close();
            elements.authForm.reset();
            showToast(mode === 'register' ? 'Account created.' : 'Signed in.');
            if (elements.checkoutButton.dataset.checkout === 'pending') {
                elements.checkoutButton.dataset.checkout = '';
                await checkout();
            }
        } catch (error) {
            setError(elements.authError, error.message);
        } finally {
            elements.authSubmit.disabled = false;
        }
    }

    async function restoreSession() {
        if (!state.accessToken) return;
        try {
            const user = await request('/auth/users/me/');
            elements.accountLabel.textContent = user.first_name || user.username || 'My account';
        } catch {
            state.accessToken = '';
            sessionStorage.removeItem(TOKEN_KEY);
        }
    }

    async function checkout() {
        setError(elements.checkoutError);
        if (!cartId()) return;
        if (!state.accessToken) {
            elements.checkoutButton.dataset.checkout = 'pending';
            setAuthMode('login');
            elements.authModal.showModal();
            return;
        }
        elements.checkoutButton.disabled = true;
        try {
            const order = await request(`${API}/orders/`, {
                method: 'POST',
                body: JSON.stringify({ cart_id: cartId() }),
            });
            localStorage.removeItem(CART_KEY);
            await loadCart();
            elements.bagModal.close();
            showToast(`Order #${order.id} created. Payment is still pending.`);
        } catch (error) {
            setError(elements.checkoutError, error.message);
        } finally {
            elements.checkoutButton.disabled = false;
        }
    }

    let searchTimer;
    elements.searchForm.addEventListener('submit', (event) => event.preventDefault());
    elements.search.addEventListener('input', () => {
        window.clearTimeout(searchTimer);
        searchTimer = window.setTimeout(() => {
            state.search = elements.search.value.trim();
            loadProducts();
        }, 250);
    });
    elements.sort.addEventListener('change', () => {
        state.ordering = elements.sort.value;
        loadProducts();
    });
    elements.categories.addEventListener('click', (event) => {
        const button = event.target.closest('[data-collection]');
        if (!button) return;
        selectCollection(button);
    });
    elements.featuredCollections.addEventListener('click', (event) => {
        const button = event.target.closest('[data-collection]');
        if (!button) return;
        selectCollection(button);
        elements.grid.scrollIntoView({ block: 'start' });
    });
    elements.grid.addEventListener('click', (event) => {
        const button = event.target.closest('[data-add]');
        if (button) addToCart(button.dataset.add, button);
    });
    elements.loadMore.addEventListener('click', () => state.nextPage && loadProducts({ append: true, url: state.nextPage }));
    elements.accountButton.addEventListener('click', () => {
        if (state.accessToken) {
            state.accessToken = '';
            sessionStorage.removeItem(TOKEN_KEY);
            elements.accountLabel.textContent = 'Sign in';
            showToast('You’re signed out.');
            return;
        }
        setAuthMode('login');
        elements.authModal.showModal();
    });
    document.querySelectorAll('.auth-tab').forEach((tab) => tab.addEventListener('click', () => setAuthMode(tab.dataset.mode)));
    elements.authForm.addEventListener('submit', submitAuth);
    elements.bagButton.addEventListener('click', async () => {
        await loadCart();
        elements.bagModal.showModal();
    });
    elements.bagItems.addEventListener('click', async (event) => {
        const button = event.target.closest('[data-remove]');
        if (!button || !cartId()) return;
        try {
            await request(`${API}/carts/${encodeURIComponent(cartId())}/items/${encodeURIComponent(button.dataset.remove)}/`, { method: 'DELETE' });
            await loadCart();
        } catch (error) {
            showToast(error.message);
        }
    });
    elements.checkoutButton.addEventListener('click', checkout);
    document.addEventListener('keydown', (event) => {
        if (event.key === '/' && !['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement.tagName)) {
            event.preventDefault();
            elements.search.focus();
        }
    });

    setAuthMode('login');
    Promise.all([loadCollections(), restoreSession(), loadCart()]).finally(() => loadProducts());

    function selectCollection(button) {
        state.collection = button.dataset.collection;
        elements.categories.querySelectorAll('.category-chip').forEach((chip) => {
            chip.classList.toggle('is-active', chip.dataset.collection === state.collection);
        });
        loadProducts();
    }
})();
