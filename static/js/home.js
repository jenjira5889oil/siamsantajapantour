let currentIndex = 0;

function moveSlide(direction) {
    const track = document.getElementById('carouselTrack');
    const card = track.querySelector('.col_sec5_1');
    const cardStyle = window.getComputedStyle(card);
    const cardWidth = card.offsetWidth + parseFloat(cardStyle.marginRight);
    const totalCards = track.querySelectorAll('.col_sec5_1').length;
    const visibleCards = 4;
    const maxIndex = totalCards - visibleCards;

    currentIndex += direction;
    if (currentIndex < 0) currentIndex = 0;
    if (currentIndex > maxIndex) currentIndex = maxIndex;

    const offset = currentIndex * cardWidth;
    track.style.transform = `translateX(-${offset}px)`;
}

let currentSlideSec4 = 0;

function moveSlideSec4(direction) {
    const track = document.getElementById("carouselTrackSec4");
    const cards = track.querySelectorAll(".col_sec4_mobile");
    const totalSlides = cards.length;
    const maxSlide = totalSlides - 1;

    currentSlideSec4 += direction;
    if (currentSlideSec4 < 0) currentSlideSec4 = 0;
    if (currentSlideSec4 > maxSlide) currentSlideSec4 = maxSlide;

    const slideWidth = cards[0].offsetWidth + 20;
    track.style.transform = `translateX(-${currentSlideSec4 * slideWidth}px)`;
}

let currentSlideSec5 = 0;

function moveSlideSec5(direction) {
    const track = document.getElementById("carouselTrackSec5");
    const cards = track.querySelectorAll(".col_sec5_mobile");
    const totalSlides = cards.length;
    const maxSlide = totalSlides - 1;

    currentSlideSec5 += direction;
    if (currentSlideSec5 < 0) currentSlideSec5 = 0;
    if (currentSlideSec5 > maxSlide) currentSlideSec5 = maxSlide;

    const slideWidth = cards[0].offsetWidth + 20;
    track.style.transform = `translateX(-${currentSlideSec5 * slideWidth}px)`;
}
let currentSlideSec5_1 = 0;

function moveSlideSec5_1(direction) {
    const track = document.getElementById("carouselTrackSec5_1");
    const wrapper = document.querySelector(".carousel-wrapper_sec5_1");
    const cards = track.querySelectorAll(".col_sec5_1_mobile");

    const cardWidth = wrapper.offsetWidth;
    const totalSlides = cards.length;
    const maxSlide = totalSlides - 1;

    currentSlideSec5_1 += direction;
    if (currentSlideSec5_1 < 0) currentSlideSec5_1 = 0;
    if (currentSlideSec5_1 > maxSlide) currentSlideSec5_1 = maxSlide;

    track.style.transform = `translateX(-${currentSlideSec5_1 * cardWidth}px)`;
}


