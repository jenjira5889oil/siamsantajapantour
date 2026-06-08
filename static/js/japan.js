function filterPackages(season, event) {
    console.log(`Filtering season: ${season}`);

    const container = document.getElementById('package-container');
    if (!container) {
        console.error("Error: 'package-container' ไม่พบใน HTML");
        return;
    }

    // ดึงค่าชื่อเมืองจาก data-attribute (ค่าเริ่มต้น: เที่ยวโตเกียว)
    const city = container.dataset.city || 'เที่ยวโตเกียว';
    const citySlug = city.toLowerCase().replace(/\s+/g, "_").replace("เที่ยว", "");

    fetch(`/japan_${citySlug}/filter/${season}`)
        .then(response => response.json())
        .then(data => {
            console.log("Data received:", data);
            container.innerHTML = '';

            if (data.error) {
                container.innerHTML = `<p>${data.error}</p>`;
                return;
            }

            if (data.length === 0) {
                container.innerHTML = '<p>ติดตามรอดูการอัพเดต</p>';
                return;
            }

            data.forEach(japanroute => {
                const packageCard = `
                    <div class="package-card">
                        <a href="/japanroute/view/${japanroute.id}">
                            <img src="${japanroute.image_url ? '/static/upload/japanroute/main/' + japanroute.image_url : '/static/images/default_image.jpg'}" alt="${japanroute.name}">
                            <div class="package-info">
                                <h2>${japanroute.name}</h2>
                                <p>${japanroute.programcode}</p>
                                <p><strong>จำนวนวัน:</strong> ${japanroute.duration}</p>
                                <p><strong>เมือง:</strong> ${japanroute.city}</p>
                                <p><strong>ฤดูแนะนำ:</strong> ${japanroute.season}</p>
                            </div>
                        </a>
                    </div>
                `;
                container.innerHTML += packageCard;
            });
        })
        .catch(error => {
            console.error("Error fetching data:", error);
        });

    // เปลี่ยนสถานะปุ่ม active
    document.querySelectorAll('.filter-button').forEach(button => {
        button.classList.remove('active');
    });

    if (event) {
        event.target.classList.add('active');
    } else {
        // ถ้าไม่มี event ให้เลือกปุ่ม "โปรแกรมทั้งหมด" เป็น active
        document.querySelector('.filter-button.active')?.classList.remove('active');
        document.querySelector('.filter-button[data-default]')?.classList.add('active');
    }
}

// โหลดข้อมูลเมื่อหน้าเว็บเปิดขึ้น (ค่าเริ่มต้น: all seasons)
window.onload = () => {
    const defaultButton = document.querySelector('.filter-button[data-default]');
    filterPackages('all', { target: defaultButton });
};
