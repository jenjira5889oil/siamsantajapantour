// อัลบั้มแยกกันเป็น array ซ้อนกัน
const albums = [
    {
        name: "กราบขอบคุณ กรุ๊ปคุณมายด์ และครอบครัว✨",
        folder: "album1",
        images: [
            "/static/img/review/album1/001.jpg",
            "/static/img/review/album1/002.jpg",
            "/static/img/review/album1/003.jpg",
            "/static/img/review/album1/004.jpg",
            "/static/img/review/album1/005.jpg",
            "/static/img/review/album1/006.jpg",
            "/static/img/review/album1/007.jpg",
            "/static/img/review/album1/008.jpg",
            "/static/img/review/album1/009.jpg",
            "/static/img/review/album1/010.jpg"
        ]
    },
    {
        name: "กราบขอบคุณ กรุ๊ปคุณเนย และครอบครัว✨",
        folder: "album2",
        images: [
            "/static/img/review/album2/001.jpg",
            "/static/img/review/album2/002.jpg",
            "/static/img/review/album2/003.jpg",
            "/static/img/review/album2/004.jpg"
        ]
    },
    {
        name: "กราบขอบคุณ กรุ๊ปคุณสมการ และครอบครัว✨",
        folder: "album3",
        images: [
            "/static/img/review/album3/001.jpg",
            "/static/img/review/album3/002.jpg",
            "/static/img/review/album3/003.jpg",
            "/static/img/review/album3/004.jpg",
            "/static/img/review/album3/005.jpg"
        ]
    },
    {
        name: "กราบขอบคุณ กรุ๊ปคุณสุชาดา และครอบครัว✨",
        folder: "album4",
        images: [
            "/static/img/review/album4/001.jpg",
            "/static/img/review/album4/002.jpg",
            "/static/img/review/album4/003.jpg",
            "/static/img/review/album4/004.jpg",
            "/static/img/review/album4/005.jpg",
            "/static/img/review/album4/006.jpg",
            "/static/img/review/album4/007.jpg"
        ]
    },
    {
        name: "กราบขอบคุณ กรุ๊ปคุณสุมณฑา และครอบครัว✨",
        folder: "album5",
        images: [
            "/static/img/review/album5/001.jpg",
            "/static/img/review/album5/002.jpg",
            "/static/img/review/album5/003.jpg",
            "/static/img/review/album5/004.jpg",
            "/static/img/review/album5/005.jpg",
            "/static/img/review/album5/006.jpg",
            "/static/img/review/album5/007.jpg",
            "/static/img/review/album5/008.jpg"
        ]
    },
    {
        name: "กราบขอบคุณ กรุ๊ปคุณปู และหมู่คณะ✨",
        folder: "album6",
        images: [
            "/static/img/review/album6/001.jpg",
            "/static/img/review/album6/002.jpg",
            "/static/img/review/album6/003.jpg",
            "/static/img/review/album6/004.jpg"
        ]
    },
    {
        name: "กราบขอบคุณ กรุ๊ปคุณจุ๊บ และครอบครัว✨",
        folder: "album7",
        images: [
            "/static/img/review/album7/001.jpg",
            "/static/img/review/album7/002.jpg",
            "/static/img/review/album7/003.jpg",
            "/static/img/review/album7/004.jpg",
            "/static/img/review/album7/005.jpg",
            "/static/img/review/album7/006.jpg",
            "/static/img/review/album7/007.jpg",
            "/static/img/review/album7/008.jpg"
        ]
    },
    {
        name: "กราบขอบคุณ กรุ๊ปคุณปู และหมู่คณะ✨",
        folder: "album8",
        images: [
            "/static/img/review/album8/001.jpg",
            "/static/img/review/album8/002.jpg",
            "/static/img/review/album8/003.jpg",
            "/static/img/review/album8/004.jpg",
            "/static/img/review/album8/005.jpg"
        ]
    }
    ,
    {
        name: "กราบขอบคุณ กรุ๊ปคุณป็อป และหมู่คณะ✨",
        folder: "album9",
        images: [
            "/static/img/review/album9/001.jpg",
            "/static/img/review/album9/002.jpg",
            "/static/img/review/album9/003.jpg",
            "/static/img/review/album9/004.jpg"
        ]
    },
    {
        name: "กราบขอบคุณ กรุ๊ปอนุวัฒน์ และครอบครัว✨",
        folder: "album10",
        images: [
            "/static/img/review/album10/001.jpg",
            "/static/img/review/album10/002.jpg",
            "/static/img/review/album10/003.jpg",
            "/static/img/review/album10/004.jpg",
            "/static/img/review/album10/005.jpg",
            "/static/img/review/album10/006.jpg",
            "/static/img/review/album10/007.jpg"
        ]
    },
    {
        name: "กราบขอบคุณ กรุ๊ปคุณแม่นงเยาว์ และครอบครัว✨",
        folder: "album11",
        images: [
            "/static/img/review/album11/001.jpg",
            "/static/img/review/album11/002.jpg",
            "/static/img/review/album11/003.jpg",
            "/static/img/review/album11/004.jpg",
            "/static/img/review/album11/005.jpg",
            "/static/img/review/album11/006.jpg",
            "/static/img/review/album11/007.jpg"
        ]
    }
];

const itemsPerPage = 8;
let currentPage = 1;
let currentAlbumIndex = 0;
let currentImageIndex = 0;

function renderAlbums() {
  const container = document.getElementById("album-list");
  container.innerHTML = "";

  const start = (currentPage - 1) * itemsPerPage;
  const end = start + itemsPerPage;
  const currentAlbums = albums.slice(start, end);

  currentAlbums.forEach((album, index) => {
    const globalIndex = start + index;
    const html = `
      <div class="album" data-album-index="${globalIndex}" onclick="openModal(${globalIndex}, 0)">
        <div class="main-image">
          <img src="${album.images[0]}" alt="รูปหลัก">
        </div>
        <div class="thumbs">
          ${album.images.slice(1, 4).map(img => `<img src="${img}" alt="">`).join('')}
        </div>
        <p class="text_name">${album.name}</p>
      </div>
    `;
    container.insertAdjacentHTML("beforeend", html);
  });

  document.getElementById("page-indicator").innerText = ` ${currentPage}`;
}

function prevPage() {
  if (currentPage > 1) {
    currentPage--;
    renderAlbums();
  }
}

function nextPage() {
  if (currentPage < Math.ceil(albums.length / itemsPerPage)) {
    currentPage++;
    renderAlbums();
  }
}

function openModal(albumIndex, imageIndex) {
  currentAlbumIndex = albumIndex;
  currentImageIndex = imageIndex;
  document.getElementById('modal').style.display = 'flex';
  updateModalImage();
}

function closeModal() {
  document.getElementById('modal').style.display = 'none';
}

function updateModalImage() {
  const imageSrc = albums[currentAlbumIndex].images[currentImageIndex];
  document.getElementById('modal-image').src = imageSrc;

  // ✅ ตัวนับรูปภาพ
  const total = albums[currentAlbumIndex].images.length;
  const current = currentImageIndex + 1;
  document.getElementById('modal-counter').textContent = `${current} / ${total}`;
}

function nextImage() {
  currentImageIndex = (currentImageIndex + 1) % albums[currentAlbumIndex].images.length;
  updateModalImage();
}

function prevImage() {
  currentImageIndex = (currentImageIndex - 1 + albums[currentAlbumIndex].images.length) % albums[currentAlbumIndex].images.length;
  updateModalImage();
}

window.addEventListener('DOMContentLoaded', renderAlbums);


const chatImages = [
    "/static/img/review/chat/001.jpg",
    "/static/img/review/chat/002.jpg",
    "/static/img/review/chat/003.jpg",
    "/static/img/review/chat/004.jpg",
    "/static/img/review/chat/005.jpg",
    "/static/img/review/chat/006.jpg",
    "/static/img/review/chat/007.jpg",
    "/static/img/review/chat/008.jpg",
    "/static/img/review/chat/009.jpg",
    "/static/img/review/chat/010.jpg",
    "/static/img/review/chat/011.jpg",
    "/static/img/review/chat/012.jpg",
    "/static/img/review/chat/013.jpg",
    "/static/img/review/chat/014.jpg",
    "/static/img/review/chat/015.jpg",
    "/static/img/review/chat/016.jpg",
    "/static/img/review/chat/017.jpg",
    "/static/img/review/chat/018.jpg",
    "/static/img/review/chat/019.jpg",
    "/static/img/review/chat/020.jpg"
];

const chatPerPage = 4;
let chatCurrentPage = 1;

function renderChatGallery() {
    const gallery = document.getElementById("chat-gallery");
    gallery.innerHTML = "";

    const start = (chatCurrentPage - 1) * chatPerPage;
    const end = start + chatPerPage;
    const visibleImages = chatImages.slice(start, end);

    visibleImages.forEach(imgSrc => {
        const img = document.createElement("img");
        img.src = imgSrc;
        img.alt = "รีวิวลูกค้า";
        img.addEventListener("click", () => openChatModal(imgSrc));
        gallery.appendChild(img);
    });

    // Update page indicator
    document.getElementById("chat-page-indicator").textContent = ` ${chatCurrentPage}`;
}

function nextChatPage() {
    const maxPage = Math.ceil(chatImages.length / chatPerPage);
    if (chatCurrentPage < maxPage) {
        chatCurrentPage++;
        renderChatGallery();
    }
}

function prevChatPage() {
    if (chatCurrentPage > 1) {
        chatCurrentPage--;
        renderChatGallery();
    }
}

// Modal functions
function openChatModal(src) {
    const modal = document.getElementById("modalsec2");
    const modalImg = document.getElementById("chat-modal-image");
    modalImg.src = src;
    modal.style.display = "flex";
}

function closeChatModal() {
    document.getElementById("modalsec2").style.display = "none";
}

document.addEventListener('DOMContentLoaded', () => {
    renderChatGallery();

    const modal = document.getElementById("modalsec2");
    modal.addEventListener("click", function (e) {
        if (e.target === modal) {
            closeChatModal();
        }
    });

    document.addEventListener("keydown", function (e) {
        if (e.key === "Escape") {
            closeChatModal();
        }
    });
});

const AWImages = [
    "/static/img/review/AW/001.jpg",
    "/static/img/review/AW/002.jpg",
    "/static/img/review/AW/003.jpg",
    "/static/img/review/AW/004.jpg",
    "/static/img/review/AW/005.jpg",
    "/static/img/review/AW/006.jpg",
    "/static/img/review/AW/007.jpg",
    "/static/img/review/AW/008.jpg",
    "/static/img/review/AW/009.jpg",
    "/static/img/review/AW/010.jpg",
    "/static/img/review/AW/011.jpg",
    "/static/img/review/AW/012.jpg",
    "/static/img/review/AW/013.jpg",
    "/static/img/review/AW/014.jpg",
    "/static/img/review/AW/015.jpg",
    "/static/img/review/AW/016.jpg"
];

const AWPerPage = 4;
let AWCurrentPage = 1;

function renderAWGallery() {
    const gallery = document.getElementById("AW-gallery");
    gallery.innerHTML = "";

    const start = (AWCurrentPage - 1) * AWPerPage;
    const end = start + AWPerPage;
    const visibleImages = AWImages.slice(start, end);

    visibleImages.forEach(imgSrc => {
        const img = document.createElement("img");
        img.src = imgSrc;
        img.alt = "รีวิวลูกค้า";
        img.addEventListener("click", () => openAWModal(imgSrc));
        gallery.appendChild(img);
    });

    document.getElementById("AW-page-indicator").textContent = `${AWCurrentPage}`;
}

function nextAWPage() {
    const maxPage = Math.ceil(AWImages.length / AWPerPage);
    if (AWCurrentPage < maxPage) {
        AWCurrentPage++;
        renderAWGallery();
    }
}

function prevAWPage() {
    if (AWCurrentPage > 1) {
        AWCurrentPage--;
        renderAWGallery();
    }
}

function openAWModal(src) {
    const modal = document.getElementById("modalsec1");
    const modalImg = document.getElementById("AW-modal-image");
    modalImg.src = src;
    modal.style.display = "flex";
}

function closeAWModal() {
    document.getElementById("modalsec1").style.display = "none";
}

document.addEventListener('DOMContentLoaded', () => {
    renderAWGallery();

    const modal = document.getElementById("modalsec1");
    modal.addEventListener("click", function (e) {
        if (e.target === modal) {
            closeAWModal();
        }
    });

    document.addEventListener("keydown", function (e) {
        if (e.key === "Escape") {
            closeAWModal();
        }
    });
});