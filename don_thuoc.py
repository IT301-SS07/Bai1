"""Module xử lý nghiệp vụ dọn danh sách đơn thuốc online tại Pharmacity."""


def make_orders():
    """Trả về 9 đơn mẫu trong ngày (có sẵn).
    Gồm 2 đơn hủy và các đơn PC1003, PC1005 bị gửi trùng liền nhau.
    Sau khi gộp đơn trùng (giảm 3) và hủy PC1005 (1 đơn) rồi bỏ đơn hủy (tổng 3 hủy) -> còn 3 đơn.
    """
    return [
        ["PC1001", "MOI", 120000],
        ["PC1002", "HUY", 85000],
        ["PC1003", "MOI", 210000],
        ["PC1003", "MOI", 210000],
        ["PC1003", "MOI", 210000],
        ["PC1004", "HUY", 50000],
        ["PC1005", "MOI", 340000],
        ["PC1005", "MOI", 340000],
        ["PC1006", "MOI", 150000],
    ]


def is_valid_order_id(order_id):
    """Kiểm tra mã đơn có đúng định dạng PC + 4 chữ số hay không."""
    if not isinstance(order_id, str):
        return False
    code = order_id.strip().upper()
    return len(code) == 6 and code.startswith("PC") and code[2:].isdigit()


def add_order(orders, order_id, amount):
    """Thêm đơn mới trạng thái 'MOI' vào cuối danh sách.
    Trả về (True, thông_báo) nếu hợp lệ, ngược lại (False, thông_báo_lỗi).
    """
    if not is_valid_order_id(order_id):
        return False, "Mã đơn không hợp lệ (phải có dạng PC + 4 chữ số, ví dụ PC1007)."
    if not isinstance(amount, int) or isinstance(amount, bool) or amount <= 0:
        return False, "Số tiền phải là số nguyên dương."

    clean_id = order_id.strip().upper()
    orders.append([clean_id, "MOI", amount])
    return True, f"Đã nhận đơn {clean_id}."


def cancel_order(orders, order_id):
    """Chuyển tất cả đơn có mã order_id đang 'MOI' sang 'HUY'.
    Trả về số lượng đơn đã chuyển trạng thái.
    """
    if not is_valid_order_id(order_id):
        return 0
    clean_id = order_id.strip().upper()
    cancelled_count = 0
    for order in orders:
        if order[0] == clean_id and order[1] == "MOI":
            order[1] = "HUY"
            cancelled_count += 1
    return cancelled_count


def compact(orders):
    """Dồn các đơn 'MOI' lên đầu danh sách tại chỗ trong một lượt, giữ nguyên thứ tự.
    Không dùng pop, remove, insert.
    Trả về tuple (số_đơn_MOI, số_lần_gán).
    """
    write_idx = 0
    assign_count = 0
    for read_idx in range(len(orders)):
        if orders[read_idx][1] == "MOI":
            if write_idx != read_idx:
                orders[write_idx] = orders[read_idx]
                assign_count += 1
            write_idx += 1
    return write_idx, assign_count


def drop_cancelled(orders):
    """Bỏ toàn bộ đơn 'HUY' tại chỗ trong một lượt.
    Trả về số lượng đơn hủy đã bị loại bỏ.
    """
    original_len = len(orders)
    kept_count, _ = compact(orders)
    del orders[kept_count:]
    return original_len - kept_count


def merge_duplicates(orders):
    """Gộp các đơn trùng mã liền nhau tại chỗ trong một lượt, giữ đơn đầu mỗi nhóm.
    Trả về số lượng đơn trùng đã gộp (loại bỏ).
    """
    n = len(orders)
    if n <= 1:
        return 0

    write_idx = 1
    for read_idx in range(1, n):
        # Chỉ giữ lại nếu mã đơn khác với đơn đứng ngay trước nó trong vùng đã giữ
        if orders[read_idx][0] != orders[write_idx - 1][0]:
            if write_idx != read_idx:
                orders[write_idx] = orders[read_idx]
            write_idx += 1

    removed_count = n - write_idx
    del orders[write_idx:]
    return removed_count


def reverse_in_place(orders):
    """Đảo ngược thứ tự danh sách tại chỗ bằng kỹ thuật hai con trỏ (hai chỉ số).
    Không dùng reverse(), [::-1], reversed().
    """
    left = 0
    right = len(orders) - 1
    while left < right:
        orders[left], orders[right] = orders[right], orders[left]
        left += 1
        right -= 1
