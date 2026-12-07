"""Dọn danh sách đơn GrabFood của nhà hàng tại chỗ."""


def is_cancelled(status):
    """Có sẵn. True nếu trạng thái là đã hủy (không phân biệt hoa thường, bỏ khoảng trắng hai đầu)."""
    return status.strip().upper() == "CANCELLED"


def remove_cancelled(orders):
    """Xóa tại chỗ mọi đơn đã hủy khỏi orders (list các bộ (mã, trạng thái)), giữ thứ tự đơn còn lại; trả về số đơn đã xóa."""
    total_orders = len(orders)
    write_idx = 0

    # Kỹ thuật hai con trỏ (đọc - ghi một lượt): dồn các đơn hợp lệ về đầu danh sách
    for read_idx in range(total_orders):
        order = orders[read_idx]
        if not is_cancelled(order[1]):
            orders[write_idx] = order
            write_idx += 1

    # Cắt bỏ phần dư thừa ở cuối list tại chỗ (O(1) bộ nhớ phụ, giữ nguyên định danh list)
    del orders[write_idx:]
    return total_orders - write_idx


def keep_last(orders, k):
    """Chỉ giữ k đơn mới nhất (cuối list) tại chỗ, theo đúng thứ tự; trả về số đơn đã bỏ."""
    total_orders = len(orders)
    if total_orders == 0:
        return 0

    if k <= 0:
        orders.clear()
        return total_orders

    if k >= total_orders:
        return 0

    drop_count = total_orders - k
    # Xóa trực tiếp đoạn phần tử cũ ở đầu danh sách tại chỗ bằng slice assignment / del
    del orders[:drop_count]
    return drop_count


def cleanup_message(orders, k):
    """Dọn đơn đã hủy rồi giữ k đơn mới nhất; trả về dòng thông báo."""
    removed_count = remove_cancelled(orders)
    dropped_count = keep_last(orders, k)
    remaining_count = len(orders)
    return f"Đã xóa {removed_count} đơn hủy, bỏ {dropped_count} đơn cũ, còn {remaining_count} đơn."


if __name__ == "__main__":
    orders = [("GF1", "DONE"), ("GF2", "CANCELLED"), ("GF3", " cancelled "), ("GF4", "DONE"),
              ("GF5", "PENDING"), ("GF6", "Cancelled"), ("GF7", "DONE")]
    same = orders
    print("Xóa đơn hủy:", remove_cancelled(orders), "|", orders)
    print("Giữ 3 đơn mới nhất:", keep_last(orders, 3), "|", orders)
    print("Vẫn là cùng một list:", same is orders)
    big = [(f"GF{k}", "CANCELLED" if k % 3 == 0 else "DONE") for k in range(200000)]
    print(cleanup_message(big, 1000), "| đơn đầu:", big[0][0])