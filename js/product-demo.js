/* ПР 15: объект, арифметика, сравнения и логические условия. */
const rubles = new Intl.NumberFormat('ru-RU', {
    style: 'currency', currency: 'RUB', maximumFractionDigits: 0
});
function formatPrice(value) {
    return rubles.format(value);
}
function calculateDiscount(product) {
    return Math.floor(product.price * product.discountPercent / 100);
}
function getProductStatus(product) {
    if (!product.inStock) return 'Нет в наличии';
    if (product.inStock && product.discountPercent > 0) return 'В наличии со скидкой';
    return 'В наличии';
}
function describeProduct(product) {
    return `${product.type} ${product.name} — ${formatPrice(product.price - calculateDiscount(product))}. ${getProductStatus(product)}.`;
}
const activeProduct = SHOP_PRODUCTS.find(item => item.id === document.body.dataset.activeProduct);
if (activeProduct) {
    console.group('ПР 15 — ' + activeProduct.name);
    console.log('Объект товара:', activeProduct);
    console.log('Цена:', formatPrice(activeProduct.price));
    console.log('Скидка:', formatPrice(calculateDiscount(activeProduct)));
    console.log('Статус:', getProductStatus(activeProduct));
    console.log('Описание:', describeProduct(activeProduct));
    console.groupEnd();
}
