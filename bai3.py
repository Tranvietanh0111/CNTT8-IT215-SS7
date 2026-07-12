"""
PHẦN 1: BÁO CÁO PHÂN TÍCH VÀ THIẾT KẾ GIẢI PHÁP

1. Phân tích bài toán (I/O)
- Input Schema: API nhận một request body định dạng JSON chứa hai trường:
  + product_id (int): Mã sản phẩm muốn mua.
  + quantity (int): Số lượng sản phẩm muốn mua.
- Output khi thành công:
  + HTTP Status Code: 201 Created.
  + Body: JSON chứa thông báo thành công và chi tiết đơn hàng vừa tạo (id đơn hàng, product_id, quantity, tổng tiền...).
- Output khi thất bại:
  + Lỗi 400 Bad Request kèm message "Số lượng mua phải lớn hơn 0" nếu quantity <= 0.
  + Lỗi 404 Not Found nếu không tìm thấy product_id trong kho.
  + Lỗi 400 Bad Request kèm message "Sản phẩm không đủ số lượng trong kho" nếu quantity > stock.

2. Thiết kế các bước xử lý
- Bước 1: Tiếp nhận dữ liệu (product_id, quantity) từ Pydantic Model.
- Bước 2 (Chặn Bẫy 2): Kiểm tra nếu quantity <= 0, lập tức raise HTTPException 400 ("Số lượng mua phải lớn hơn 0").
- Bước 3: Tìm kiếm sản phẩm trong products_db theo product_id. Nếu không thấy, raise HTTPException 404 ("Product not found").
- Bước 4 (Chặn Bẫy 1): So sánh quantity với tồn kho (stock) của sản phẩm tìm được. Nếu quantity > stock, raise HTTPException 400 ("Sản phẩm không đủ số lượng trong kho").
- Bước 5: Cập nhật dữ liệu: Trừ đi số lượng (quantity) vào tồn kho (stock) của sản phẩm trong products_db.
- Bước 6: Tạo object đơn hàng mới, gán ID tự động, tính tổng tiền và lưu vào orders_db.
- Bước 7: Trả về HTTP 201 Created cùng với thông tin đơn hàng vừa tạo.
"""

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI()

products_db = [
    {"id": 101, "name": "Bàn phím cơ", "stock": 5, "price": 1200000.0},
    {"id": 102, "name": "Chuột Gaming", "stock": 2, "price": 600000.0}
]

orders_db = []

class OrderCreate(BaseModel):
    product_id: int
    quantity: int

@app.post("/orders", status_code=status.HTTP_201_CREATED)
def create_order(order: OrderCreate):
    if order.quantity <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Số lượng mua phải lớn hơn 0"
        )

    target_product = next((p for p in products_db if p["id"] == order.product_id), None)
    
    if not target_product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    if order.quantity > target_product["stock"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Sản phẩm không đủ số lượng trong kho"
        )

    target_product["stock"] -= order.quantity

    new_order = {
        "id": len(orders_db) + 1,
        "product_id": order.product_id,
        "quantity": order.quantity,
        "total_price": target_product["price"] * order.quantity
    }
    
    orders_db.append(new_order)

    return {"message": "Tạo đơn hàng thành công", "data": new_order}