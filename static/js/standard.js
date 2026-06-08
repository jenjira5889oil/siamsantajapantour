let faqContainer = document.querySelector(".faq-container");

if (faqContainer) {
    let faqItems = Array.from(document.querySelectorAll(".faq-item"));

    // สุ่มลำดับของคำถามใหม่
    let shuffledItems = faqItems.sort(() => 0.5 - Math.random());

    // เอาเฉพาะ 5 อันแรกมาแสดง
    faqContainer.innerHTML = "";
    shuffledItems.slice(0, 5).forEach(item => {
        faqContainer.appendChild(item);
    });

    // ฟังก์ชันเปิด-ปิดคำตอบ
    document.querySelectorAll(".faq-item").forEach(item => {
        item.addEventListener("click", function () {
            let answer = this.querySelector(".faq-answer");
            let icon = this.querySelector(".toggle-btn");

            if (answer.style.display === "block") {
                answer.style.display = "none";
                icon.textContent = "+";
            } else {
                answer.style.display = "block";
                icon.textContent = "-";
            }
        });
    });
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
