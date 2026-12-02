(() => {
    'use strict';
    const byId = id => document.getElementById(id);
    const products = new Map(SHOP_PRODUCTS.map(product => [product.id, product]));
    const finalPrice = product => product.price - calculateDiscount(product);
    const key = 'shopproject-kr4-cart-v1';
    const maxQuantity = 9;
    const toast = byId('cart-toast');
    let timer;
    function announce(text) {
        clearTimeout(timer);
        toast.textContent = text;
        timer = setTimeout(() => { toast.textContent = ''; }, 4500);
    }
    function readCart() {
        const cart = new Map();
        try {
            const saved = JSON.parse(localStorage.getItem(key) || '{}');
            for (const [id, quantity] of Object.entries(saved || {})) {
                if (products.get(id)?.inStock && Number.isInteger(quantity) && quantity > 0) {
                    cart.set(id, Math.min(quantity, maxQuantity));
                }
            }
        } catch { /* Continue with an empty cart if storage is unavailable. */ }
        return cart;
    }
    let cart = readCart();
    function saveCart() {
        try {
            localStorage.setItem(key, JSON.stringify(Object.fromEntries(cart)));
            return true;
        } catch {
            return false;
        }
    }
    function node(tag, className = '', text) {
        const element = document.createElement(tag);
        element.className = className;
        if (typeof text === 'string') element.textContent = text;
        return element;
    }
    function action(product, value, text, label, disabled = false) {
        const button = node('button', value === 'remove' ? 'cart-remove' : 'icon-button', text);
        button.type = 'button';
        button.dataset.product = product.id;
        button.dataset.cartAction = value;
        button.setAttribute('aria-label', label + ': ' + product.name);
        button.disabled = disabled;
        return button;
    }
    function renderCart() {
        const count = [...cart.values()].reduce((sum, quantity) => sum + quantity, 0);
        document.querySelectorAll('[data-cart-count]').forEach(place => { place.textContent = count; });
        const items = byId('cart-items');
        if (!items) return;
        const rows = [];
        let total = 0, discount = 0;
        for (const [id, quantity] of cart) {
            const product = products.get(id);
            total += finalPrice(product) * quantity;
            discount += calculateDiscount(product) * quantity;
            const row = node('li');
            const title = node('div', 'cart-item-name');
            const link = node('a', '', product.name);
            link.href = product.file;
            title.append(link, node('span', '', product.type + ' · ' + formatPrice(finalPrice(product))));
            const controls = node('div', 'quantity');
            controls.append(action(product, 'minus', '−', 'Уменьшить количество', quantity <= 1),
                node('span', '', String(quantity)), action(product, 'plus', '+', 'Увеличить количество', quantity >= maxQuantity));
            row.append(title, controls, action(product, 'remove', 'Убрать', 'Убрать из корзины'));
            rows.push(row);
        }
        items.replaceChildren(...rows);
        byId('cart-empty').hidden = count > 0;
        byId('checkout-section').hidden = count === 0;
        byId('total-count').textContent = count;
        byId('total-discount').textContent = formatPrice(discount);
        byId('total-price').textContent = formatPrice(total);
    }
    document.addEventListener('click', event => {
        const add = event.target.closest('[data-add]');
        if (add) {
            const product = products.get(add.dataset.add);
            const quantity = cart.get(product?.id) || 0;
            if (!product?.inStock) return;
            if (quantity >= maxQuantity) { announce('Можно добавить не более 9 штук одного товара.'); return; }
            cart.set(product.id, quantity + 1);
            const saved = saveCart();
            renderCart();
            announce(saved ? product.name + ' — в корзине.' : 'Браузер блокирует сохранение корзины. Изменение действует до закрытия страницы.');
            return;
        }
        const button = event.target.closest('[data-cart-action]');
        if (!button) return;
        const {product, cartAction} = button.dataset;
        const quantity = cart.get(product);
        if (!quantity) return;
        if (cartAction === 'remove') cart.delete(product);
        else cart.set(product, Math.max(1, Math.min(maxQuantity, quantity + (cartAction === 'plus' ? 1 : -1))));
        const saved = saveCart();
        renderCart();
        const replacements = [...byId('cart-items').querySelectorAll('button:not(:disabled)')];
        (replacements.find(item => item.dataset.product === product && item.dataset.cartAction === cartAction) ||
            replacements.find(item => item.dataset.product === product) || replacements[0] ||
            byId('cart-empty').querySelector('a')).focus();
        if (!saved) announce('Браузер блокирует сохранение корзины.');
    });
    byId('order-form')?.addEventListener('submit', event => {
        event.preventDefault();
        if (!cart.size) return;
        event.currentTarget.reset();
        cart.clear();
        saveCart();
        renderCart();
        const done = byId('order-done');
        done.hidden = false;
        done.querySelector('h2').focus();
    });
    window.addEventListener('storage', event => {
        if (event.key === key || event.key === null) { cart = readCart(); renderCart(); }
    });
    renderCart();

    const filters = byId('catalog-filters');
    if (!filters) return;
    const cards = new Map([...document.querySelectorAll('[data-product-card]')].map(card => [card.dataset.productCard, card]));
    const sort = byId('catalog-sort');
    function filterCatalog() {
        const query = byId('catalog-query').value.toLowerCase().trim();
        const category = byId('catalog-category').value;
        const min = byId('price-from').valueAsNumber;
        const max = byId('price-to').valueAsNumber;
        const inStock = byId('catalog-stock').checked;
        const found = SHOP_PRODUCTS.filter(product =>
            (!query || `${product.name} ${product.type} ${product.intro}`.toLowerCase().includes(query)) &&
            (!category || category === product.category) &&
            (Number.isNaN(min) || finalPrice(product) >= min) &&
            (Number.isNaN(max) || finalPrice(product) <= max) &&
            (!inStock || product.inStock));
        if (sort.value !== 'default') found.sort((a, b) => (finalPrice(a) - finalPrice(b)) * (sort.value === 'low' ? 1 : -1));
        byId('catalog-results').replaceChildren(...found.map(product => cards.get(product.id)));
        byId('catalog-status').textContent = 'Найдено: ' + found.length;
        byId('catalog-empty').hidden = found.length > 0;
    }
    filters.addEventListener('submit', event => { event.preventDefault(); filterCatalog(); });
    filters.addEventListener('input', filterCatalog);
    filters.addEventListener('reset', () => { sort.value = 'default'; setTimeout(filterCatalog, 0); });
    sort.addEventListener('change', filterCatalog);
})();
