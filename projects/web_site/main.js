
(() => {
  const formatKZT = (value) => {
    try {
      return new Intl.NumberFormat('ru-KZ', {
        style: 'currency',
        currency: 'KZT',
        maximumFractionDigits: 0,
      }).format(value);
    } catch {
      return `${value} ₸`;
    }
  };

  const CATEGORIES = [
    {
      id: 'phones',
      label: 'Смартфоны',
      image: 'Photo/5343837244021739674.jpg',
    },
    {
      id: 'laptops',
      label: 'Ноутбуки',
      image: 'Photo/5343837244021739677.jpg',
    },
    {
      id: 'monitors',
      label: 'Мониторы',
      image: 'Photo/5343837244021739679.jpg',
    },
    {
      id: 'pcs',
      label: 'Игровые ПК',
      image: 'Photo/5343837244021739684.jpg',
    },
    {
      id: 'accessories',
      label: 'Аксессуары',
      image: 'Photo/5343837244021739681.jpg',
    },
    {
      id: 'cables',
      label: 'Кабели и адаптеры',
      image: 'Photo/5343837244021739688.jpg',
    },
  ];

  const PRODUCTS = [
    {
      id: 'p-iphone-15-pro',
      title: 'Apple iPhone 15 Pro 256GB',
      category: 'phones',
      price: 699000,
      image: 'Photo/5343837244021739674.jpg',
      description: 'A17 Pro, 120Hz, титановый корпус.',
    },
    {
      id: 'p-samsung-s24',
      title: 'Samsung Galaxy S24 256GB',
      category: 'phones',
      price: 529000,
      image: 'Photo/5343837244021739678.jpg',
      description: 'AMOLED, отличная камера, быстрый чип.',
    },
    {
      id: 'p-xiaomi-14',
      title: 'Xiaomi 14 256GB',
      category: 'phones',
      price: 399000,
      image: 'Photo/5343837244021739674.jpg',
      description: 'Яркий дисплей, высокая производительность.',
    },
    {
      id: 'l-asus-tuf',
      title: 'ASUS TUF Gaming (i7/16GB/RTX 4060)',
      category: 'laptops',
      price: 649000,
      image: 'Photo/5343837244021739677.jpg',
      description: 'Игровой ноутбук для работы и игр.',
    },
    {
      id: 'l-lenovo-legion',
      title: 'Lenovo Legion (Ryzen 7/16GB/RTX 4060)',
      category: 'laptops',
      price: 699000,
      image: 'Photo/5343837244021739679.jpg',
      description: 'Сильное охлаждение и высокая производительность.',
    },
    {
      id: 'm-lg-ultragear',
      title: 'LG UltraGear 27" 165Hz',
      category: 'monitors',
      price: 189000,
      image: 'Photo/5343837244021739679.jpg',
      description: 'Высокая частота обновления, быстрый отклик.',
    },
    {
      id: 'm-samsung-odyssey',
      title: 'Samsung Odyssey 32" 144Hz',
      category: 'monitors',
      price: 249000,
      image: 'Photo/5343837244021739675.jpg',
      description: 'Большая диагональ для игр и работы.',
    },
    {
      id: 'pc-rgb-gaming',
      title: 'Gaming PC (Ryzen 5/16GB/RTX 4060)',
      category: 'pcs',
      price: 799000,
      image: 'Photo/5343837244021739684.jpg',
      description: 'Сборка с RGB и отличным FPS в играх.',
    },
    {
      id: 'a-headphones',
      title: 'Наушники беспроводные (ANC)',
      category: 'accessories',
      price: 59000,
      image: 'Photo/5343837244021739681.jpg',
      description: 'Шумоподавление и комфортная посадка.',
    },
    {
      id: 'a-keyboard',
      title: 'Механическая клавиатура RGB',
      category: 'accessories',
      price: 45000,
      image: 'Photo/5343837244021739683.jpg',
      description: 'Свичи, подсветка, удобство набора.',
    },
    {
      id: 'c-usb-c',
      title: 'Набор USB-C / HDMI / адаптеры',
      category: 'cables',
      price: 19000,
      image: 'Photo/5343837244021739688.jpg',
      description: 'Кабели и переходники на каждый день.',
    },
    {
      id: 't-tablet-pro',
      title: 'Планшет для учебы и работы (10.9")',
      category: 'accessories',
      price: 219000,
      image: 'Photo/5343837244021739689.jpg',
      description: 'Удобен для заметок, учебы и просмотра контента.',
    },
    {
      id: 'a-speakers',
      title: 'Комплект акустики 2.0 для ПК',
      category: 'accessories',
      price: 39000,
      image: 'Photo/5343837244021739687.jpg',
      description: 'Чистый звук для музыки, фильмов и игр.',
    },
    {
      id: 'w-work-setup',
      title: 'Work From Home Setup (комплект)',
      category: 'pcs',
      price: 499000,
      image: 'Photo/5343837244021739686.jpg',
      description: 'Рабочее место: монитор + периферия (демо).',
    },
  ];

  const els = {
    categories: document.getElementById('categories'),
    productGrid: document.getElementById('productGrid'),
    resultsMeta: document.getElementById('resultsMeta'),
    searchInput: document.getElementById('searchInput'),
    cartButton: document.getElementById('cartButton'),
    cartCount: document.getElementById('cartCount'),
    cartDrawer: document.getElementById('cartDrawer'),
    cartItems: document.getElementById('cartItems'),
    cartTotal: document.getElementById('cartTotal'),
    checkoutBtn: document.getElementById('checkoutBtn'),
  };

  const state = {
    category: 'all',
    query: '',
    cart: {},
  };

  const CART_STORAGE_KEY = 'techshop_cart_v1';

  const loadCart = () => {
    try {
      const raw = localStorage.getItem(CART_STORAGE_KEY);
      if (!raw) return {};
      const parsed = JSON.parse(raw);
      if (!parsed || typeof parsed !== 'object') return {};
      return parsed;
    } catch {
      return {};
    }
  };

  const saveCart = () => {
    try {
      localStorage.setItem(CART_STORAGE_KEY, JSON.stringify(state.cart));
    } catch {
      // ignore
    }
  };

  const getProductById = (id) => PRODUCTS.find((p) => p.id === id);

  const getCartCount = () => Object.values(state.cart).reduce((sum, qty) => sum + qty, 0);

  const getCartTotal = () => {
    return Object.entries(state.cart).reduce((sum, [id, qty]) => {
      const product = getProductById(id);
      if (!product) return sum;
      return sum + product.price * qty;
    }, 0);
  };

  const setDrawerOpen = (open) => {
    if (!els.cartDrawer) return;
    els.cartDrawer.classList.toggle('is-open', open);
    els.cartDrawer.setAttribute('aria-hidden', open ? 'false' : 'true');
  };

  const setCategory = (categoryId) => {
    state.category = categoryId;
    document.querySelectorAll('.segmented__btn').forEach((btn) => {
      btn.classList.toggle('is-active', btn.dataset.category === categoryId);
    });
    render();
  };

  const matchesFilter = (product) => {
    const okCategory = state.category === 'all' || product.category === state.category;
    if (!okCategory) return false;
    const q = state.query.trim().toLowerCase();
    if (!q) return true;
    return (
      product.title.toLowerCase().includes(q) ||
      (product.description || '').toLowerCase().includes(q)
    );
  };

  const renderCategories = () => {
    if (!els.categories) return;
    els.categories.innerHTML = CATEGORIES.map((c) => {
      const bg = `url('${c.image}')`;
      return `
        <div class="cat" role="button" tabindex="0" data-set-category="${c.id}" style="--cat-bg: ${bg}">
          <div class="cat__label">${c.label}</div>
        </div>
      `;
    }).join('');
  };

  const renderProducts = (products) => {
    if (!els.productGrid) return;
    els.productGrid.innerHTML = products.map((p) => {
      return `
        <article class="card" data-product-id="${p.id}">
          <div class="card__img">
            <img src="${p.image}" alt="${p.title}" loading="lazy" />
          </div>
          <div class="card__body">
            <h3 class="card__title">${p.title}</h3>
            <div class="card__meta">${p.description || ''}</div>
            <div class="price">
              <div class="price__value">${formatKZT(p.price)}</div>
            </div>
            <div class="card__actions">
              <button class="btn btn--primary" data-add-to-cart="${p.id}" type="button">В корзину</button>
            </div>
          </div>
        </article>
      `;
    }).join('');
  };

  const renderCart = () => {
    if (!els.cartItems || !els.cartTotal || !els.cartCount) return;

    const entries = Object.entries(state.cart)
      .map(([id, qty]) => ({ product: getProductById(id), qty }))
      .filter((x) => x.product && x.qty > 0);

    els.cartCount.textContent = String(getCartCount());
    els.cartTotal.textContent = formatKZT(getCartTotal());

    if (entries.length === 0) {
      els.cartItems.innerHTML = `<div class="cart__empty">Корзина пустая. Добавь товары из каталога.</div>`;
      return;
    }

    els.cartItems.innerHTML = entries.map(({ product, qty }) => {
      return `
        <div class="cart-item" data-cart-id="${product.id}">
          <div class="cart-item__img"><img src="${product.image}" alt="${product.title}" /></div>
          <div>
            <p class="cart-item__title">${product.title}</p>
            <div class="cart-item__row">
              <div class="qty">
                <button class="btn qty__btn" data-qty-minus="${product.id}" type="button">-</button>
                <div>${qty}</div>
                <button class="btn qty__btn" data-qty-plus="${product.id}" type="button">+</button>
              </div>
              <div class="price__value">${formatKZT(product.price * qty)}</div>
            </div>
            <div class="cart-item__row">
              <div class="card__meta">${formatKZT(product.price)} / шт</div>
              <button class="btn btn--danger" data-remove-from-cart="${product.id}" type="button">Удалить</button>
            </div>
          </div>
        </div>
      `;
    }).join('');
  };

  const addToCart = (productId) => {
    state.cart[productId] = (state.cart[productId] || 0) + 1;
    saveCart();
    renderCart();
  };

  const removeFromCart = (productId) => {
    delete state.cart[productId];
    saveCart();
    renderCart();
  };

  const changeQty = (productId, delta) => {
    const current = state.cart[productId] || 0;
    const next = current + delta;
    if (next <= 0) {
      delete state.cart[productId];
    } else {
      state.cart[productId] = next;
    }
    saveCart();
    renderCart();
  };

  const render = () => {
    const filtered = PRODUCTS.filter(matchesFilter);
    if (els.resultsMeta) {
      els.resultsMeta.textContent = `${filtered.length} товаров`;
    }
    renderProducts(filtered);
    renderCart();
  };

  const onClick = (e) => {
    const target = e.target;
    if (!(target instanceof HTMLElement)) return;

    const close = target.closest('[data-close-drawer="true"]');
    if (close) {
      setDrawerOpen(false);
      return;
    }

    const addBtn = target.closest('[data-add-to-cart]');
    if (addBtn) {
      addToCart(addBtn.getAttribute('data-add-to-cart'));
      return;
    }

    const rmBtn = target.closest('[data-remove-from-cart]');
    if (rmBtn) {
      removeFromCart(rmBtn.getAttribute('data-remove-from-cart'));
      return;
    }

    const plusBtn = target.closest('[data-qty-plus]');
    if (plusBtn) {
      changeQty(plusBtn.getAttribute('data-qty-plus'), 1);
      return;
    }

    const minusBtn = target.closest('[data-qty-minus]');
    if (minusBtn) {
      changeQty(minusBtn.getAttribute('data-qty-minus'), -1);
      return;
    }

    const cat = target.closest('[data-set-category]');
    if (cat) {
      setCategory(cat.getAttribute('data-set-category'));
      return;
    }

    const tabBtn = target.closest('.segmented__btn');
    if (tabBtn) {
      setCategory(tabBtn.dataset.category);
      return;
    }
  };

  const onKeyDown = (e) => {
    if (e.key === 'Escape') setDrawerOpen(false);
  };

  const init = () => {
    state.cart = loadCart();
    renderCategories();

    document.addEventListener('click', onClick);
    document.addEventListener('keydown', onKeyDown);

    if (els.searchInput) {
      els.searchInput.addEventListener('input', (e) => {
        state.query = e.target.value;
        render();
      });
    }

    if (els.cartButton) {
      els.cartButton.addEventListener('click', () => setDrawerOpen(true));
    }

    if (els.checkoutBtn) {
      els.checkoutBtn.addEventListener('click', () => {
        const total = getCartTotal();
        if (total <= 0) {
          alert('Корзина пустая');
          return;
        }
        alert(`Заказ оформлен (демо). Сумма: ${formatKZT(total)}`);
        state.cart = {};
        saveCart();
        renderCart();
        setDrawerOpen(false);
      });
    }

    render();
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();

