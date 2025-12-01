# Sử dụng Python image nhẹ
FROM python:3.9-slim

# Thiết lập thư mục làm việc
WORKDIR /app

# Copy file requirements và cài đặt
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy toàn bộ code vào container
COPY ./app ./app

# Mở port 5000
EXPOSE 5000

# Lệnh chạy app (trỏ vào file main.py trong thư mục app)
CMD ["python", "app/main.py"]