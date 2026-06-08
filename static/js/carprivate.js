function showContent_sec3(id, button) {
    // ซ่อนทุก content
    document.querySelectorAll('.content_sec3_2').forEach(el => {
        el.style.display = 'none';
        el.classList.remove('expanded');
    });

    // ลบ class active จากปุ่มทั้งหมด
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });

    // แสดง content ที่เลือก
    const content = document.getElementById(id);
    content.style.display = 'block';

    // ตรวจสอบความสูง หากเกิน 200px ให้แสดง fade และปุ่ม
    setTimeout(() => {
        const fade = content.querySelector('.fade-bottom');
        const btn = content.querySelector('.read-more-btn');
        if (content.scrollHeight > 200) {
            fade?.classList.remove('hidden');
            btn?.classList.remove('hidden');
        } else {
            fade?.classList.add('hidden');
            btn?.classList.add('hidden');
        }
    }, 50);

    // ตั้งปุ่มที่เลือกให้ active
    button.classList.add('active');
}

function toggleExpand(contentId) {
    const content = document.getElementById(contentId);
    const isExpanded = content.classList.contains('expanded');
    const btn = document.getElementById(`read-more-btn-${contentId}`);
    const fade = content.querySelector('.fade-bottom');

    if (isExpanded) {
        // ปิดข้อมูล
        content.classList.remove('expanded');
        fade?.classList.remove('hidden');
        btn.textContent = "ดูเงื่อนไขทั้งหมด +";
    } else {
        // เปิดข้อมูล
        content.classList.add('expanded');
        fade?.classList.add('hidden');
        btn.textContent = "ปิดเงื่อนไขทั้งหมด -";
    }
}

// แสดง content แรกเริ่มต้น
window.onload = () => {
    const firstTab = document.querySelector('.tab-btn.active');
    if (firstTab) {
        showContent_sec3('button1', firstTab);
    }
};
