"""Generate the static storefront and its browser data from data/products.json."""
from pathlib import Path
from html import escape
import json

root = Path(__file__).resolve().parents[1]
products = json.loads((root / 'data/products.json').read_text())
categories = {'audio': 'Аудио', 'desktop': 'Периферия', 'accessories': 'Аксессуары'}

icons = {
    'logo': '<path d="M12 2.5 22 8v8l-10 5.5L2 16V8Z M2 8l10 5.5L22 8m-10 5.5v8"/>',
    'bag': '<path d="M5 8h14l1.5 13h-17L5 8Zm4 1V6a3 3 0 0 1 6 0v3"/>',
    'arrow': '<path d="M4 12h15m-6-6 6 6-6 6"/>',
    'delivery': '<path d="M3 5h12v12H3zm12 5h4l3 3v4h-7"/><circle cx="7" cy="18" r="2"/><circle cx="18" cy="18" r="2"/>',
    'shield': '<path d="M12 22c5-3 8-7 8-12V5l-8-3-8 3v5c0 5 3 9 8 12Z M8 12l3 3 5-6"/>',
    'help': '<path d="M4 13v-2a8 8 0 0 1 16 0v2m-16-2H3v7h4v-7H4Zm16 0h1v7h-4v-7h3Zm1 7c0 2-2 3-5 3h-3"/>',
    'filter': '<path d="M4 7h16M7 12h10M10 17h4"/>',
}

def icon(name):
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + icons[name] + '</svg>'

def money(value):
    return f'{value:,}'.replace(',', '\u00a0') + '\u00a0₽'

def price(p):
    return p['price'] - p['price'] * p['discountPercent'] // 100

def prices(p):
    return f'<strong>{money(price(p))}</strong>' + (f'<del><span class="sr-only">До скидки: </span>{money(p["price"])}</del>' if p['discountPercent'] else '')

def picture(p, cls='', sizes='(min-width: 1024px) 25vw, (min-width: 768px) 45vw, 90vw', lazy=True):
    n = p['image']
    loading = ' loading="lazy"' if lazy else ' fetchpriority="high"'
    return f'<picture class="{cls}"><img src="images/images-{n}.jpeg" srcset="images/images-{n}-240.jpeg 240w, images/images-{n}.jpeg {p["width"]}w" sizes="{sizes}" width="{p["width"]}" height="{p["height"]}" alt="{p["alt"]}"{loading}></picture>'

def card(p):
    badge = f'−{p["discountPercent"]}%' if p['discountPercent'] else p['label'] if p['inStock'] else 'Нет в наличии'
    unavailable = ' disabled' if not p['inStock'] else ''
    return f'''<article class="product-card" data-product-card="{p['id']}">
      <a class="card-image" href="{p['file']}" aria-label="Открыть товар {p['name']}">{picture(p)}</a>{f'<span class="tag card-tag">{badge}</span>' if badge else ''}
      <div class="card-body">
        <p class="card-type">{p['type']}</p><h3><a href="{p['file']}">{p['name']}</a></h3>
        <p class="price">{prices(p)}</p>
        <div class="card-actions">
          <a class="text-link" href="{p['file']}" aria-label="Подробнее о {p['name']}">Подробнее {icon('arrow')}</a>
          <button type="button" class="icon-button" data-add="{p['id']}" aria-label="В корзину: {p['name']}"{unavailable}>{icon('bag')}</button>
        </div>
      </div>
    </article>'''

def layout(title, description, main, nav='', page_id=''):
    links = [('index.html','Главная'), ('catalog.html','Каталог'), ('contacts.html','Контакты')]
    menu = ''.join(f'<a href="{href}"' + (' aria-current="page"' if nav == href else '') + f'>{label}</a>' for href,label in links)
    return f'''<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{escape(description, quote=True)}">
  <meta name="theme-color" content="#f1f3fb">
  <title>{escape(title)} — ShopProject</title>
  <link rel="icon" href="images/brand.svg" type="image/svg+xml">
  <link rel="stylesheet" href="css/style.css">
  <link rel="stylesheet" href="css/responsive.css">
  <script src="js/product-data.js" defer></script>
  <script src="js/product-demo.js" defer></script>
  <script src="js/main.js" defer></script>
</head>
<body{f' data-active-product="{page_id}"' if page_id else ''}>
  <a class="skip-link" href="#main">К содержимому</a>
  <header class="site-header">
    <div class="shell header-inner">
      <a class="brand" href="index.html"><span class="brand-mark">{icon('logo')}</span><span>Shop<span class="brand-accent">Project</span></span></a>
      <nav class="site-nav" aria-label="Основное меню">{menu}</nav>
      <a class="cart-link" href="order.html"{' aria-current="page"' if nav == 'order.html' else ''}>{icon('bag')}<span>Корзина</span><span class="cart-count" data-cart-count>0</span></a>
    </div>
  </header>
  <main id="main" class="shell" tabindex="-1">
{main}
  </main>
  <p class="toast" id="cart-toast" role="status"></p>
  <footer class="site-footer">
    <div class="shell footer-inner">
      <div><a class="brand" href="index.html"><span class="brand-mark">{icon('logo')}</span><span>Shop<span class="brand-accent">Project</span></span></a><p>Техника и аксессуары для рабочего места.</p></div>
      <nav aria-label="Ссылки в подвале">{menu}<a href="order.html">Корзина</a></nav>
      <p class="footer-note">© 2026 ShopProject<br>Учебная витрина · покупки и оплата не проводятся</p>
    </div>
  </footer>
</body>
</html>
'''

def write(file, text):
    (root / file).write_text(text, encoding='utf-8')

def crumbs(label, parent=False):
    return f'<nav class="breadcrumbs" aria-label="Хлебные крошки"><a href="index.html">Главная</a>{"<a href=\"catalog.html\">Каталог</a>" if parent else ""}<span aria-current="page">{label}</span></nav>'

h = products[0]
benefits = ''.join(
    f'<div class="benefit"><span class="benefit-icon">{icon(i)}</span><div><h2>{title}</h2><p>{text}</p></div></div>'
    for i, title, text in [('delivery', 'Удобное оформление', 'Товары и итог в одной корзине'), ('shield', 'Понятный выбор', 'Характеристики на каждой странице'), ('help', 'Поддержка', 'Ответы на частые вопросы')]
)
home = f'''    <section class="hero">
      <div class="hero-copy"><p class="eyebrow hero-label"><span></span> Техника на каждый день</p>
        <h1>Техника, с которой<br class="hero-break"> <em>удобнее.</em></h1>
        <p class="hero-lead">Наушники, периферия и аксессуары для работы, игр и вашего пространства.</p>
        <div class="hero-actions"><a class="button primary" href="catalog.html">Смотреть каталог {icon('arrow')}</a><a class="button hero-secondary" href="{h['file']}">О наушниках H1</a></div>
      </div>
      <a class="hero-product" href="{h['file']}">
        <span class="hero-orbit" aria-hidden="true"></span><span class="hero-type">Аудио <span>H1</span></span>
        {picture(h, 'hero-image', '(min-width: 1024px) 380px, (min-width: 768px) 34vw, 60vw', False)}
        <span class="hero-caption"><span><small>Выбор недели</small><strong>ShopProject H1</strong></span><strong>{money(price(h))}</strong></span>
      </a>
    </section>
    <section class="benefits" aria-label="Возможности магазина">{benefits}</section>
    <section class="store-section" id="popular">
      <div class="section-heading"><div><p class="eyebrow">Витрина</p><h2>Популярные товары</h2></div><a class="text-link" href="catalog.html">Весь каталог {icon('arrow')}</a></div>
      <div class="products-grid home-grid">{''.join(card(p) for p in products)}</div>
    </section>
    <section class="band"><div><p class="eyebrow">Нужна помощь?</p><h2>Выберите технику под свои задачи</h2><p>Сравните характеристики в карточках или посмотрите ответы на частые вопросы.</p></div><a class="button secondary" href="contacts.html">Связаться с нами {icon('arrow')}</a></section>'''
write('index.html', layout('Техника и аксессуары', 'Наушники, клавиатуры, мыши и аксессуары для рабочего места.', home, 'index.html'))

category_links = ''.join(f'<option value="{key}">{label}</option>' for key, label in categories.items())
catalog = f'''    {crumbs('Каталог')}
    <header class="page-intro"><p class="eyebrow">Выберите своё</p><h1>Каталог техники</h1><p>Четыре устройства для рабочего места, игр и музыки.</p></header>
    <div class="catalog-layout">
      <aside class="glass filters">
        <h2>{icon('filter')} Фильтры</h2>
        <form id="catalog-filters">
          <label for="catalog-query">Поиск по товарам</label><input id="catalog-query" type="search" placeholder="Например, мышь">
          <label for="catalog-category">Категория</label><select id="catalog-category"><option value="">Все категории</option>{category_links}</select>
          <fieldset><legend>Цена, ₽</legend><div class="price-range"><div><label for="price-from">От</label><input id="price-from" type="number" min="0" placeholder="0"></div><div><label for="price-to">До</label><input id="price-to" type="number" min="0" placeholder="7900"></div></div></fieldset>
          <label class="checkbox"><input type="checkbox" id="catalog-stock"> Только в наличии</label>
          <button class="button secondary" type="reset">Сбросить фильтры</button>
        </form>
      </aside>
      <section class="catalog-main" aria-labelledby="results-title">
        <div class="catalog-tools"><div><h2 id="results-title">Все товары</h2><p id="catalog-status" role="status">Найдено: 4</p></div>
          <div><label class="sr-only" for="catalog-sort">Сортировка</label><select id="catalog-sort"><option value="default">По умолчанию</option><option value="low">Сначала дешевле</option><option value="high">Сначала дороже</option></select></div>
        </div>
        <p class="glass empty" id="catalog-empty" hidden>Товары не найдены. Попробуйте поменять фильтры.</p>
        <div class="products-grid" id="catalog-results">{''.join(card(p) for p in products)}</div>
      </section>
    </div>'''
write('catalog.html', layout('Каталог', 'Поиск, фильтрация и сортировка товаров ShopProject.', catalog, 'catalog.html'))

for p in products:
    badges = ''.join(f'<li>{escape(f)}</li>' for f in p['features'])
    specs = ''.join(f'<tr><th scope="row">{escape(key)}</th><td>{escape(value)}</td></tr>' for key,value in p['specs'])
    related = [r for r in products if r != p][:3]
    buy = f'<button type="button" class="button primary" data-add="{p["id"]}">{icon("bag")} В корзину</button>' if p['inStock'] else '<button class="button primary" type="button" disabled>Нет в наличии</button>'
    status = ('В наличии' if p['inStock'] else 'Нет в наличии')
    detail = f'''    {crumbs(p['name'], parent=True)}
    <section class="detail">
      <div class="detail-photo glass">{picture(p, 'detail-image', '(min-width: 768px) 45vw, 92vw', False)}</div>
      <div class="detail-info">
        <p class="eyebrow">{p['type']}</p><h1>{p['name']}</h1>
        <p class="detail-intro">{p['intro']}</p>
        <ul class="feature-list">{badges}</ul>
        <div class="detail-offer glass">
          <p class="stock{' unavailable' if not p['inStock'] else ''}"><span></span>{status}</p>
          <p class="price">{prices(p)}{f'<span class="tag">−{p["discountPercent"]}%</span>' if p['discountPercent'] else ''}</p>
          <div class="actions">{buy}<a class="button secondary" href="order.html">К корзине</a></div>
        </div>
      </div>
    </section>
    <section class="store-section glass specs" aria-labelledby="specs-title">
      <p class="eyebrow">Детали</p><h2 id="specs-title">Характеристики</h2>
      <p class="table-hint" id="table-hint">На узком экране таблицу можно прокрутить вбок.</p>
      <div class="table-scroll" tabindex="0" role="region" aria-label="Таблица характеристик" aria-describedby="table-hint"><table><caption class="sr-only">Характеристики {p['name']}</caption>
        <thead><tr><th scope="col">Параметр</th><th scope="col">Значение</th></tr></thead><tbody>{specs}</tbody>
      </table></div>
    </section>
    <section class="store-section faq"><h2>Вопрос о товаре</h2><details class="glass"><summary>{p['question']}</summary><p>{p['answer']}</p></details></section>
    <section class="store-section"><div class="section-heading"><h2>Ещё в каталоге</h2><a class="text-link" href="catalog.html">Все товары {icon('arrow')}</a></div>
      <div class="products-grid related-grid">{''.join(card(r) for r in related)}</div>
    </section>'''
    write(p['file'], layout(p['name'], p['intro'], detail, page_id=p['id']))

order = f'''    {crumbs('Корзина')}
    <header class="page-intro"><p class="eyebrow">Ваш заказ</p><h1>Корзина</h1><p>Проверьте товары и количество перед оформлением.</p></header>
    <div class="checkout">
      <div>
        <section class="glass panel" aria-labelledby="cart-title">
          <h2 id="cart-title">Выбранные товары</h2>
          <p id="cart-empty">В корзине пока ничего нет. <a href="catalog.html">Перейти в каталог</a></p>
          <ul id="cart-items" class="cart-items"></ul>
          <noscript><p>Для корзины нужен JavaScript.</p></noscript>
        </section>
        <section class="glass panel checkout-form" id="checkout-section" aria-labelledby="checkout-title" hidden>
          <h2 id="checkout-title">Данные для заявки</h2>
          <p>Это учебное оформление. Данные не отправляются, оплата не проводится.</p>
          <form id="order-form" method="post" action="order.html">
            <div class="form-grid">
              <div><label for="order-name">Имя</label><input id="order-name" autocomplete="given-name" minlength="2" required></div>
              <div><label for="order-email">Электронная почта</label><input id="order-email" type="email" autocomplete="email" required></div>
              <div><label for="order-phone">Телефон (необязательно)</label><input id="order-phone" type="tel" autocomplete="tel"></div>
              <div><label for="order-method">Получение</label><select id="order-method"><option>Самовывоз</option><option>Доставка</option></select></div>
              <div class="field-wide"><label for="order-comment">Комментарий (необязательно)</label><textarea id="order-comment" rows="3" maxlength="500"></textarea></div>
            </div>
            <label class="checkbox"><input type="checkbox" required> Я понимаю, что это пробное оформление</label>
            <button type="submit" class="button primary">Проверить заявку {icon('arrow')}</button>
          </form>
        </section>
        <section class="glass panel confirmation" id="order-done" hidden><h2 tabindex="-1">Заявка проверена</h2><p>Форма прошла проверку. Данные не отправлены, заказ и оплата не созданы.</p><a class="button secondary" href="catalog.html">Вернуться в каталог</a></section>
      </div>
      <aside class="glass panel totals" aria-labelledby="total-title">
        <h2 id="total-title">Итого</h2>
        <dl><div><dt>Товаров</dt><dd id="total-count">0</dd></div><div><dt>Скидка</dt><dd id="total-discount">0 ₽</dd></div><div class="total-row"><dt>К оплате</dt><dd id="total-price">0 ₽</dd></div></dl>
        <a class="button secondary" href="catalog.html">Продолжить выбор</a>
      </aside>
    </div>'''
write('order.html', layout('Корзина и заявка', 'Корзина с количеством, итоговой суммой и учебной формой.', order, 'order.html'))

contacts = f'''    {crumbs('Контакты')}
    <header class="page-intro"><p class="eyebrow">На связи</p><h1>Контакты и помощь</h1><p>Ответы о товарах, корзине и оформлении заявки.</p></header>
    <div class="contacts-layout">
      <section class="glass panel"><span class="benefit-icon">{icon('help')}</span><h2>О магазине</h2><p>ShopProject — учебная витрина техники. Можно посмотреть товары и попробовать оформление. Мы не принимаем оплату и не отправляем заказы.</p><a class="button primary" href="catalog.html">В каталог {icon('arrow')}</a></section>
      <section class="faq" aria-labelledby="general-faq">
        <h2 id="general-faq">Частые вопросы</h2>
        <details class="glass"><summary>Где посмотреть характеристики?</summary><p>Откройте нужный товар из каталога. У каждой модели своя страница с фотографией, описанием и таблицей.</p></details>
        <details class="glass"><summary>Как поменять количество?</summary><p>Перейдите в корзину и нажмите «+» или «−» рядом с товаром. Итог пересчитается автоматически.</p></details>
        <details class="glass"><summary>Отправляются ли данные заявки?</summary><p>Нет, форма проверяет поля в браузере. Личные данные не передаются и не сохраняются после проверки.</p></details>
      </section>
    </div>'''
write('contacts.html', layout('Контакты и помощь', 'Информация об учебной витрине и ответы на вопросы.', contacts, 'contacts.html'))
sitemap = ['index.html', 'catalog.html', *(p['file'] for p in products), 'order.html', 'contacts.html']
write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
      + ''.join(f'  <url><loc>https://ogmi4len.github.io/KR4/{name}</loc></url>\n' for name in sitemap) + '</urlset>\n')
write('js/product-data.js', '// Сгенерировано из data/products.json. Команда: python3 tools/build_site.py\nconst SHOP_PRODUCTS = ' + json.dumps(products, ensure_ascii=False, indent=2) + ';\n')
