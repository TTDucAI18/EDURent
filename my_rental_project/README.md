# EduRent - Nền tảng Thuê Thiết Bị Đồ Án Sinh Viên

![Python](https://img.shields.io/badge/Python-3.9-blue) ![Flask](https://img.shields.io/badge/Flask-2.3-green) ![Docker](https://img.shields.io/badge/Docker-Ready-blue) ![Status](https://img.shields.io/badge/Status-Development-yellow)

## Giới thiệu
**EduRent** là dự án website giúp kết nối sinh viên kỹ thuật cần thuê linh kiện (mạch, motor, cảm biến...) phục vụ đồ án/bài tập lớn với những người có thiết bị nhàn rỗi.

Dự án tập trung vào trải nghiệm tìm kiếm nhanh, tính toán chi phí minh bạch và tích hợp hệ thống đánh giá rủi ro (Fraud Detection) để bảo vệ người cho thuê.

---

## Tính năng nổi bật (Key Features)

1.  **Tìm kiếm & Lọc (Search & Filter):** Tìm linh kiện theo tên, danh mục (Board, Sensor, Motor...) nhanh chóng.
2.  **Gợi ý thông minh (Recommendation):**
    * Gợi ý sản phẩm liên quan (Cross-selling).
    * Gợi ý dựa trên AI/Tag (trong tương lai).
3.  **Hệ thống An toàn (Fraud Detection System):**
    * Tự động tính điểm rủi ro (Risk Score) dựa trên hành vi người dùng.
    * Chặn các giao dịch từ tài khoản mới tạo (< 24h) hoặc thuê giá trị quá lớn bất thường.
4.  **Tính tiền Real-time:** Tự động tính tổng tiền dựa trên số ngày chọn ngay trên giao diện.
5.  **Đánh giá & Uy tín:** Hiển thị Rating sao và Review của chủ shop.

---

## Tech Stack

* **Backend:** Python (Flask Framework).
* **Database:** SQLite (Môi trường Dev), PostgreSQL (Môi trường Prod).
* **ORM:** SQLAlchemy.
* **Frontend:** HTML5, CSS3, Bootstrap 5, Jinja2 Template.
* **Infrastructure:** Docker, Docker Compose.

---

## Cấu trúc dự án

```text
EduRent/
├── app/
│   ├── static/          # Chứa file CSS, JS, Images
│   ├── templates/       # Các file HTML (Jinja2)
│   │   ├── base.html    # Layout chung (Header/Footer)
│   │   ├── index.html   # Trang chủ (Search, List, Banner)
│   │   └── product_detail.html # Trang chi tiết & Logic thuê
│   └── main.py          # ⚙️ CORE: File vận hành chính (Routes, Models, Logic)
├── instance/            # Chứa file database (rental.db)
├── Dockerfile           # Cấu hình build Image
├── docker-compose.yml   # Cấu hình chạy Container
├── requirements.txt     # Các thư viện phụ thuộc
└── README.md            # Tài liệu hướng dẫn