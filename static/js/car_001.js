function showContent(id) {
  // ซ่อนทุกเนื้อหา
  const sections = document.querySelectorAll('.content_sec1');
  sections.forEach(section => section.style.display = 'none');

  // แสดงเนื้อหาที่เลือก
  const selectedContent = document.getElementById(id);
  if (selectedContent) {
      selectedContent.style.display = 'block';
  }

  // ลบ active จากปุ่มทั้งหมด
  const buttons = document.querySelectorAll('.headcar');
  buttons.forEach(button => button.classList.remove('active'));

  // เพิ่ม active ให้กับปุ่มที่ตรง id
  const activeButton = document.querySelector(`.headcar[onclick="showContent('${id}')"]`);
  if (activeButton) {
      activeButton.classList.add('active');
  }

  console.log(`Showing content for: ${id}`);
}

function showContent_sec3(buttonId, button) {
  // ซ่อนทุก div ของ content_sec3_2
  const allContents = document.querySelectorAll('.content_sec3_2');
  allContents.forEach(content => {
      content.style.display = 'none';
  });

  // แสดง div ที่เกี่ยวข้อง
  const targetContent = document.getElementById(buttonId);
  if (targetContent) {
      targetContent.style.display = 'block';
  }

  // ลบ active ออกจากปุ่มทั้งหมด
  const allButtons = document.querySelectorAll('.button_sec3');
  allButtons.forEach(btn => btn.classList.remove('active'));

  // เพิ่ม active ให้ปุ่มที่ถูกคลิก
  button.classList.add('active');
}

// เมื่อโหลดหน้าเว็บ
document.addEventListener('DOMContentLoaded', () => {
  const params = new URLSearchParams(window.location.search);
  const car = params.get('car');

  if (car && document.getElementById(car)) {
      showContent(car);
  } else {
      showContent('voxy');
  }
});




// ฟังก์ชันเลื่อนกลับไปยัง <div class="all_banname_car">
function scrollToAllBanName() {
    const target = document.querySelector('.all_banname_car');
    target.scrollIntoView({ behavior: 'smooth' });
}

const backToTopButton = document.getElementById('backToTop');
const triggerHeight = 500; // ความสูงที่ต้องการให้แสดงปุ่ม

const mediaQuery = window.matchMedia('(max-width: 1100px)');

function checkScroll() {
    if (!mediaQuery.matches) { // ตรวจสอบว่าไม่ใช่โหมดมือถือ
        if (window.scrollY > triggerHeight) {
            backToTopButton.style.display = 'block'; // แสดงปุ่ม
        } else {
            backToTopButton.style.display = 'none'; // ซ่อนปุ่ม
        }
    } else {
        backToTopButton.style.display = 'none'; // ซ่อนปุ่มในโหมดมือถือ
    }
}

// ตรวจสอบเมื่อมีการเลื่อนหน้า
window.addEventListener('scroll', checkScroll);

// ตรวจสอบเมื่อเปลี่ยนขนาดหน้าจอ
mediaQuery.addEventListener('change', checkScroll);

// เรียกฟังก์ชันเพื่อตรวจสอบสถานะเริ่มต้น
checkScroll();

const slider = document.querySelector('.slider');
const slides = document.querySelectorAll('.slider img');
const prevBtn = document.querySelector('.prev');
const nextBtn = document.querySelector('.next');

let currentIndex = 0;
const slidesToShow = 3;
const totalSlides = slides.length;
let autoSlideInterval;

// ฟังก์ชันอัปเดตตำแหน่งสไลด์
function updateSlider() {
  const slideWidth = slides[0].clientWidth;
  slider.style.transform = `translateX(-${currentIndex * slideWidth}px)`;
}

// ฟังก์ชันเลื่อนไปข้างหน้า
function nextSlide() {
  if (currentIndex < totalSlides - slidesToShow) {
    currentIndex++;
  } else {
    currentIndex = 0; // วนกลับไปเริ่มต้น
  }
  updateSlider();
}

// ฟังก์ชันเลื่อนไปข้างหลัง
function prevSlide() {
  if (currentIndex > 0) {
    currentIndex--;
  } else {
    currentIndex = totalSlides - slidesToShow;
  }
  updateSlider();
}

// รีเซ็ตเวลาออโต้สไลด์
function resetAutoSlide() {
  clearInterval(autoSlideInterval);
  autoSlideInterval = setInterval(nextSlide, 3000);
}

// Event listener สำหรับปุ่ม
prevBtn.addEventListener('click', () => {
  prevSlide();
  resetAutoSlide();
});

nextBtn.addEventListener('click', () => {
  nextSlide();
  resetAutoSlide();
});

window.addEventListener('resize', updateSlider);

// เริ่ม auto slide
autoSlideInterval = setInterval(nextSlide, 3000);

