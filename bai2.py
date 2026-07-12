"""
PHẦN 1: CHỈ RA LỖI BẰNG TEST CASE CỤ THỂ

Test case 1: Cập nhật trạng thái cho đơn hàng không tồn tại
- Dữ liệu gửi lên: PUT /orders/999/status với status="SHIPPING"
- Kết quả hiện tại: HTTP 200 OK, Body: {"statusCode": 200, "message": "Cập nhật thành công", "data": null}
- Kết quả đúng mong muốn: HTTP 404 Not Found, Body: {"detail": "Order not found"}
- Lỗi phát hiện: Sử dụng hàm print() thay vì raise HTTPException để ngắt luồng khi không tìm thấy đơn hàng. Hệ thống vẫn tiếp tục chạy xuống dưới và trả về kết quả 200 OK sai lệch.

Test case 2: Cập nhật trạng thái không hợp lệ
- Dữ liệu gửi lên: PUT /orders/1/status với status="TRONG_SANG"
- Kết quả hiện tại: HTTP 200 OK, Body: {"error": "Trạng thái không hợp lệ"}
- Kết quả đúng mong muốn: HTTP 422 Unprocessable Entity (nếu dùng Enum) hoặc HTTP 400 Bad Request, Body thông báo lỗi chi tiết.
- Lỗi phát hiện: Sử dụng lệnh return dictionary thông thường để báo lỗi nên API vẫn trả về mã 200 OK. Đồng thời, code đang dùng "Magic String" (mảng hardcode ["PENDING", "SHIPPING",...]) để kiểm tra logic thay vì dùng Enum.
"""

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from enum import Enum

app = FastAPI()

orders_db = [
    {"id": 1, "customer_name": "Nguyen Van A", "status": "PENDING"},
    {"id": 2, "customer_name": "Tran Thi B", "status": "SHIPPING"}
]

class OrderStatus(str, Enum):
    PENDING = "PENDING"
    SHIPPING = "SHIPPING"
    DELIVERED = "DELIVERED"

class StatusUpdate(BaseModel):
    status: OrderStatus

@app.get("/orders/{order_id}")
def get_order(order_id: int):
    order = next((o for o in orders_db if o["id"] == order_id), None)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Order not found"
        )
    return order

@app.put("/orders/{order_id}/status")
def update_order_status(order_id: int, data: StatusUpdate):
    order = next((o for o in orders_db if o["id"] == order_id), None)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
        
    order["status"] = data.status.value

    return {"message": "Cập nhật thành công", "data": order}