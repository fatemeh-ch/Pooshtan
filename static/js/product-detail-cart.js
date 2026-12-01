
const cartColorButtons = document.querySelectorAll('.product-color');
const sizeButtons = document.querySelectorAll('.product-size');
const variantStocks = document.querySelectorAll('.product-variant-stock');

const selectedColor = document.querySelector('#selected-color');
const selectedSize = document.querySelector('#selected-size');
const selectedQuantity = document.querySelector('#selected-quantity');

const quantityValue = document.querySelector('#quantity-value');

const decreaseButton = document.querySelector('.decrease-quantity');
const increaseButton = document.querySelector('.increase-quantity');

const toastContainer = document.querySelector('.toast-container');


// Show Toast Message

function showToast(message) {

    const toast = document.createElement('div');

    toast.className = 'toast-message toast-error';
    toast.textContent = message;

    toastContainer.appendChild(toast);

    setTimeout(() => {

        toast.classList.add('hide');

        setTimeout(() => {
            toast.remove();
        }, 300);

    }, 4000);

}


// Get Selected Variant Stock

function getSelectedStock() {

    const variant = Array.from(variantStocks).find(stock => {

        return stock.dataset.colorId === selectedColor.value &&
            stock.dataset.sizeId === selectedSize.value;

    });

    if (!variant) {
        return 0;
    }

    return Number(variant.dataset.stock);

}


// Reset Product Quantity

let quantity = 1;

function resetQuantity() {

    quantity = 1;

    quantityValue.textContent = quantity;
    selectedQuantity.value = quantity;

}


// Select Product Color

cartColorButtons.forEach(button => {

    button.addEventListener('click', () => {

        cartColorButtons.forEach(color => {
            color.classList.remove('active');
        });

        button.classList.add('active', 'selected');

        selectedColor.value = button.dataset.colorId;

        resetQuantity();

    });

});


// Select Product Size

sizeButtons.forEach(button => {

    button.addEventListener('click', event => {

        event.preventDefault();

        sizeButtons.forEach(size => {
            size.classList.remove('active');
        });

        button.classList.add('active');

        selectedSize.value = button.dataset.sizeId;

        resetQuantity();

    });

});


// Increase Product Quantity

increaseButton.addEventListener('click', () => {

    if (!selectedSize.value) {
        showToast('لطفاً سایز محصول را انتخاب کنید.');
        return;
    }

    const stock = getSelectedStock();

    if (stock < 1) {
        showToast('این ترکیب رنگ و سایز موجود نیست.');
        return;
    }

    if (quantity >= stock) {
        showToast(`از این محصول فقط ${stock} عدد موجود است.`);
        return;
    }

    quantity++;

    quantityValue.textContent = quantity;
    selectedQuantity.value = quantity;

});


// Decrease Product Quantity

decreaseButton.addEventListener('click', () => {

    if (quantity > 1) {

        quantity--;

        quantityValue.textContent = quantity;
        selectedQuantity.value = quantity;

    }

});


// Set Default Selected Color

if (cartColorButtons.length > 0) {

    selectedColor.value = cartColorButtons[0].dataset.colorId;

}



/*
====================
Hide Toast Messages
====================
*/

const toasts = document.querySelectorAll('.toast-message');

toasts.forEach((toast) => {

    setTimeout(() => {
        toast.classList.add('hide');

        setTimeout(() => {
            toast.remove();
        }, 300);

    }, 4000);

});
