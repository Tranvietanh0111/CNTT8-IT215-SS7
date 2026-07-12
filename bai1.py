"""
PHẦN 1: CHỈ RA LỖI BẰNG TEST CASE CỤ THỂ

Test case 1: Lấy chi tiết đơn hàng không tồn tại
- Dữ liệu gửi lên: order_id = 999
- Kết quả hiện tại: HTTP 200 OK, Body: {"message": "Order not found"}
- Kết quả đúng mong muốn: HTTP 404 Not Found, Body: {"detail": "Order not found"}
- Lỗi phát hiện: Không sử dụng HTTPException để trả về đúng mã trạng thái lỗi (404), dẫn đến API luôn trả về mã 200 "ảo".

Test case 2: Lấy chi tiết đơn hàng hợp lệ
- Dữ liệu gửi lên: order_id = 1
- Kết quả hiện tại: HTTP 200 OK, Body: {"id": 1, "customer_name": "Nguyen Van A", "total_amount": 1500000.0, "profit_margin": 0.25, "supplier_id": "SUP_DELL_01"}
- Kết quả đúng mong muốn: HTTP 200 OK, Body: {"id": 1, "customer_name": "Nguyen Van A", "total_amount": 1500000.0}
- Lỗi phát hiện: Lộ thông tin nhạy cảm. Hàm trả về trực tiếp toàn bộ dữ liệu từ orders_db mà không lọc qua một Response Model dành cho Public.
"""

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI()

orders_db = [
    {
        "id": 1,
        "customer_name": "Nguyen Van A",
        "total_amount": 1500000.0,
        "profit_margin": 0.25,
        "supplier_id": "SUP_DELL_01"
    },
    {
        "id": 2,
        "customer_name": "Tran Thi B",
        "total_amount": 350000.0,
        "profit_margin": 0.30,
        "supplier_id": "SUP_LOGI_02"
    }
]

class OrderPublic(BaseModel):
    id: int
    customer_name: str
    total_amount: float

@app.get("/orders/{order_id}", response_model=OrderPublic)
def get_order_detail(order_id: int):
    for order in orders_db:
        if order["id"] == order_id:
            return order
            
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Order not found"
    )