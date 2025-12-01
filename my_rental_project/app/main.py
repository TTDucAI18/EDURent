from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin, login_user, LoginManager, login_required, current_user, logout_user
import random
from datetime import datetime, timedelta

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev_key_nhom_minh'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///rental.db'
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# --- 1. MODELS (DATABASE SQL) ---
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))
    # [NEW] Thêm thời gian tạo tài khoản
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    category = db.Column(db.String(50)) 
    price_per_day = db.Column(db.Integer)
    image_url = db.Column(db.String(200))
    description = db.Column(db.Text)
    owner_name = db.Column(db.String(100))
    
    # [NEW] Thêm các trường mới
    condition = db.Column(db.String(50))  # VD: "Mới 99%", "Đã qua sử dụng"
    owner_rating = db.Column(db.Float, default=5.0) # VD: 4.5 sao
    review_count = db.Column(db.Integer, default=0) # Số lượng đánh giá

def check_fraud_risk(user, total_amount, rental_days):
    """
    Hàm tính điểm rủi ro (Risk Score).
    Trả về: (is_blocked: bool, reason: str)
    """
    risk_score = 0
    reasons = []

    # Rule 1: Tài khoản "Non" (Mới tạo dưới 24h)
    account_age = datetime.utcnow() - user.created_at
    if account_age.total_seconds() < 86400: # 86400s = 24h
        risk_score += 40
        reasons.append("Tài khoản mới tạo < 24h")

    # Rule 2: Giá trị đơn hàng lớn (VD: > 500k sinh viên thường nghèo :D)
    if total_amount > 500000:
        risk_score += 30
        reasons.append("Giá trị đơn hàng lớn")

    # Rule 3: Thuê quá lâu (> 20 ngày)
    if rental_days > 20:
        risk_score += 40
        reasons.append("Thuê dài ngày bất thường")

    # TỔNG HỢP: Nếu Risk Score > 60 -> Chặn luôn (Fraud)
    if risk_score >= 60:
        return True, f"RỦI RO CAO ({risk_score} điểm): " + ", ".join(reasons)
    
    return False, "An toàn"

# --- 2. AI RECOMMENDATION ENGINE (MOCKUP) ---
def get_ai_recommendations(user_history=None):
    # Logic: Nếu user từng xem "Arduino", gợi ý "Cảm biến", "Dây cắm"
    # Ở đây mình giả lập random các sản phẩm hot để demo
    all_products = Product.query.all()
    if not all_products:
        return []
    return random.sample(all_products, min(len(all_products), 4))

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- 3. ROUTES ---
@app.route('/')
def index():
    # Lấy tham số từ URL (VD: /?q=arduino&cat=Board)
    search_query = request.args.get('q', '')
    category_filter = request.args.get('cat', '')
    
    # Base query
    query = Product.query

    # Logic lọc
    if search_query:
        # Tìm kiếm tương đối theo tên (SQL LIKE %...%)
        query = query.filter(Product.name.contains(search_query))
    
    if category_filter:
        query = query.filter_by(category=category_filter)

    # Lấy kết quả (sắp xếp mới nhất trước)
    products = query.order_by(Product.id.desc()).all()

    # AI Recommendation (Giữ nguyên hoặc cải tiến nhẹ)
    recommendations = get_ai_recommendations()

    # Truyền thêm danh sách category để làm menu lọc
    categories = ["Board", "Module", "Motor", "Sensor", "Phụ kiện"]
    
    return render_template('index.html', 
                           products=products, 
                           recommendations=recommendations,
                           categories=categories,
                           search_query=search_query)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # Logic đăng nhập đơn giản
        username = request.form.get('username')
        user = User.query.filter_by(username=username).first()
        if user:
            login_user(user)
            return redirect(url_for('index'))
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

# Hàm tạo data giả để test khi chạy lần đầu
def create_dummy_data():
    with app.app_context():
        db.create_all()
        if not Product.query.first():
            p1 = Product(name="Arduino Uno R3", category="Board", price_per_day=5000, 
                         image_url="https://via.placeholder.com/150", description="Mạch zin, chưa hàn header", 
                         owner_name="Nhóm 1", condition="Mới 99%", owner_rating=4.8, review_count=12)
            # ... Tạo thêm p2, p3 tương tự
            db.session.add(p1)
            db.session.commit()

@app.route('/product/<int:product_id>', methods=['GET', 'POST'])
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    
    # --- 1. XỬ LÝ KHI BẤM "THUÊ NGAY" (POST) ---
    if request.method == 'POST':
        # Kiểm tra đăng nhập
        if not current_user.is_authenticated:
            flash('Vui lòng đăng nhập để thuê đồ!', 'warning')
            return redirect(url_for('login'))
            
        start_date_str = request.form.get('start_date')
        end_date_str = request.form.get('end_date')
        
        try:
            # Chuyển đổi chuỗi ngày (String) sang Object thời gian (Datetime)
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d')
            
            # Logic tính toán số ngày
            delta = end_date - start_date
            rental_days = delta.days + 1  # +1 vì tính cả ngày bắt đầu
            
            # Validation cơ bản
            if rental_days <= 0:
                flash('Ngày trả phải sau ngày nhận!', 'danger')
                return redirect(request.url)
            
            # Tính tổng tiền dự kiến
            total_amount = rental_days * product.price_per_day

            # === [CORE FEATURE] HỆ THỐNG PHÁT HIỆN GIAN LẬN ===
            is_blocked, reason = check_fraud_risk(current_user, total_amount, rental_days)

            if is_blocked:
                # Nếu phát hiện rủi ro: Chặn ngay lập tức và in log cảnh báo
                print(f"[SECURITY WARNING] Blocked User: {current_user.username} - Reason: {reason}")
                flash(f'Yêu cầu bị TỪ CHỐI do vi phạm chính sách an toàn: {reason}. Vui lòng liên hệ Admin.', 'danger')
                return redirect(request.url) # Giữ user ở lại trang hiện tại
            
            # === NẾU AN TOÀN -> CHO PHÉP THUÊ ===
            # (Tại đây bạn có thể thêm code lưu vào database bảng Order)
            flash(f'Thành công! Đơn thuê {rental_days} ngày (Tổng: {"{:,.0f}".format(total_amount)}đ) đã được gửi tới chủ shop.', 'success')
            return redirect(url_for('index'))

        except ValueError:
            # Bắt lỗi nếu user cố tình nhập ngày sai định dạng
            flash('Dữ liệu ngày tháng không hợp lệ!', 'danger')
            return redirect(request.url)

    # --- 2. LOGIC GỢI Ý SẢN PHẨM TƯƠNG TỰ (GET) ---
    related_products = Product.query.filter_by(category=product.category)\
                                    .filter(Product.id != product.id)\
                                    .limit(4).all()

    # --- 3. MOCKUP REVIEWS (DỮ LIỆU GIẢ) ---
    reviews = [
        {"user": "Minh Đỗ", "rating": 5, "content": "Mạch chạy ngon, chủ shop nhiệt tình support code.", "date": "20/10/2023"},
        {"user": "Hải Nguyễn", "rating": 4, "content": "Hàng hơi cũ tí nhưng vẫn dùng tốt cho đồ án.", "date": "18/10/2023"},
        {"user": "Lan Anh", "rating": 5, "content": "Giao nhanh, giá rẻ hơn mua mới nhiều.", "date": "15/10/2023"}
    ]

    return render_template('product_detail.html', 
                           product=product, 
                           related_products=related_products,
                           reviews=reviews)
if __name__ == '__main__':
    create_dummy_data()
    app.run(host='0.0.0.0', port=5000, debug=True)