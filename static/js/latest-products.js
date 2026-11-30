/*
========
Latest Products Carousel
========
*/

const latestList = document.querySelector(
    '.latest-products-wrapper .product-list'
);

const latestCards = document.querySelectorAll(
    '.latest-products-wrapper .product-item'
);

const latestPreviousButton = document.querySelector('.latest-previous-button');
const latestNextButton = document.querySelector('.latest-next-button');

let latestIndex = 0;

function showLatestProducts(direction) {

    if (!latestList || latestCards.length === 0) return;

    const cardWidth = latestCards[0].offsetWidth;
    const gap = parseFloat(getComputedStyle(latestList).gap);

    const visibleWidth = latestList.parentElement.offsetWidth;

    const maxIndex = Math.max(
        0,
        Math.ceil(
            (latestCards.length * (cardWidth + gap) - gap - visibleWidth) /
            (cardWidth + gap)
        )
    );

    latestIndex = Math.max(
        0,
        Math.min(latestIndex + direction, maxIndex)
    );

    latestList.style.transform =
        `translateX(-${latestIndex * (cardWidth + gap)}px)`;

}

if (latestNextButton) {
    latestNextButton.addEventListener('click', () => {
        showLatestProducts(1);
    });
}

if (latestPreviousButton) {
    latestPreviousButton.addEventListener('click', () => {
        showLatestProducts(-1);
    });
}