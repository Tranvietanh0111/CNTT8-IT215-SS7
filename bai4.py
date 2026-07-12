"""
PHẦN 1: PHÂN TÍCH & ĐỀ XUẤT ĐA GIẢI PHÁP

1. Phân tích Input/Output
- Input bài toán: Path Parameter `order_id` (kiểu số nguyên).
- Output thành công: Mã trạng thái HTTP 200 OK kèm thông tin trạng thái thanh toán (`payment_status`) và phương thức thanh toán (`method`).
- Output thất bại: 
  + Lỗi HTTP 404 Not Found nếu không tìm thấy đơn hàng (Xử lý Bẫy 1).
  + Lỗi HTTP 500 Internal Server Error kèm thông báo thân thiện (không lộ Stack Trace) nếu xảy ra lỗi hệ thống bất ngờ (Xử lý Bẫy 2).

2. Đề xuất tối thiểu 2 giải pháp
- Giải pháp 1 (Lưu dữ liệu dạng List): Giữ nguyên danh sách `orders_list`. Khi tìm kiếm, sử dụng vòng lặp `for` để duyệt từ đầu đến cuối danh sách (Linear Search). Độ phức tạp thời gian là O(n).
- Giải pháp 2 (Lưu dữ liệu dạng Dict): Chuyển đổi dữ liệu sang dạng Dictionary (Hash Map) với Key chính là `order_id`. Khi tìm kiếm, chỉ cần gọi `orders_dict.get(order_id)`. Độ phức tạp thời gian là O(1).

---

PHẦN 2: SO SÁNH & LỰA CHỌN GIẢI PHÁP

| Tiêu chí | Giải pháp 1: Duyệt List | Giải pháp 2: Dùng Dict |
| :--- | :--- | :--- |
| Tốc độ tìm kiếm | Chậm (O(n)), mất thời gian duyệt qua từng phần tử. | Cực nhanh (O(1)), tra cứu trực tiếp qua khóa (Key). |
| Bộ nhớ tiêu hao | Tiết kiệm bộ nhớ hơn. | Tốn nhiều bộ nhớ hơn một chút do cơ chế Hashing. |
| Độ dễ hiểu | Khá dễ hiểu với người mới (dùng vòng lặp for, if). | Rất trực quan, code ngắn gọn chỉ bằng một dòng lệnh. |
| Khả năng bảo trì | Kém, code trở nên cồng kềnh khi thêm nhiều logic. | Cao, dễ dàng lấy, cập nhật hoặc xóa dữ liệu qua Key. |
| Bối cảnh phù hợp | Dữ liệu rất nhỏ, ít khi cần tìm kiếm. | Dữ liệu lớn (hàng vạn đơn hàng), cần độ trễ thấp (Low Latency). |

* Kết luận lựa chọn: 
Chọn Giải pháp 2 (Dùng Dict). Đối với hệ thống phát sinh hàng vạn đơn hàng mỗi ngày như bối cảnh đề bài đưa ra, tốc độ phản hồi (Latency) là yếu tố sống còn. Sự đánh đổi một chút bộ nhớ (Memory) để lấy tốc độ tra cứu O(1) của Dictionary là hoàn toàn xứng đáng và là tiêu chuẩn thiết kế tối ưu.
"""

from fastapi import FastAPI, HTTPException, status
import logging

app = FastAPI()


orders_dict = {
    1: {"code": "SP001", "payment_status": "PAID", "method": "BANK_TRANSFER"},
    2: {"code": "SP002", "payment_status": "UNPAID", "method": "NONE"}
}


@app.get("/orders/{order_id}/payment")
def get_payment_history(order_id: int):
    try:
        order = orders_dict.get(order_id)

        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order not found"
            )

        return {
            "payment_status": order["payment_status"],
            "method": order["method"]
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Đã xảy ra sự cố hệ thống, vui lòng thử lại sau."
        )
