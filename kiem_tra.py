"""Bộ kiểm thử tự động 7 mục cho module Pharmacity Order Cleanup CLI."""

import subprocess
import sys
import time
from don_thuoc import (
    add_order,
    cancel_order,
    compact,
    drop_cancelled,
    make_orders,
    merge_duplicates,
    reverse_in_place,
)


def test_1_sample_and_add_cancel():
    """Mục 1: Kiểm tra dữ liệu mẫu, thêm đơn và hủy đơn."""
    orders = make_orders()
    assert len(orders) == 9, "make_orders phải trả về 9 đơn"

    ok, _ = add_order(orders, "pc1007", 99000)
    assert ok and len(orders) == 10 and orders[-1] == ["PC1007", "MOI", 99000]

    bad_id, _ = add_order(orders, "ABC123", 50000)
    bad_amt, _ = add_order(orders, "PC1008", -100)
    assert not bad_id and not bad_amt and len(orders) == 10

    cnt = cancel_order(orders, "pc1005")
    assert cnt == 2, f"Phải hủy 2 đơn PC1005, nhận được {cnt}"
    assert cancel_order(orders, "pc1005") == 0, "Hủy lại đơn đã hủy phải trả về 0"
    print("[PASS] Mục 1: Dữ liệu mẫu, nhận đơn và hủy đơn.")


def test_2_compact_and_drop_cancelled():
    """Mục 2: Kiểm tra compact và drop_cancelled giữ thứ tự và làm tại chỗ."""
    orders = make_orders()
    ref_id = id(orders)
    kept, assigns = compact(orders)
    assert id(orders) == ref_id, "compact phải thao tác tại chỗ"
    assert kept == 7, f"Phải giữ 7 đơn MOI, nhận được {kept}"
    assert assigns == 6, f"Số lần gán trên 9 đơn mẫu phải là 6, nhận được {assigns}"

    orders2 = make_orders()
    removed = drop_cancelled(orders2)
    assert removed == 2
    assert [o[0] for o in orders2] == [
        "PC1001", "PC1003", "PC1003", "PC1003", "PC1005", "PC1005", "PC1006"
    ], "Bẫy 1: Không giữ đúng thứ tự sau khi bỏ đơn hủy"
    print("[PASS] Mục 2: compact và drop_cancelled giữ đúng thứ tự tại chỗ.")


def test_3_merge_duplicates():
    """Mục 3: Kiểm tra gộp đơn trùng liền nhau (Bẫy 2)."""
    orders = make_orders()
    ref_id = id(orders)
    merged = merge_duplicates(orders)
    assert id(orders) == ref_id
    assert merged == 3, f"Phải gộp 3 đơn trùng, nhận được {merged}"
    assert len(orders) == 6

    # Bẫy 2: A, B, A không gộp
    aba = [["PC1001", "MOI", 10000], ["PC1002", "MOI", 20000], ["PC1001", "MOI", 10000]]
    assert merge_duplicates(aba) == 0 and len(aba) == 3, "Bẫy 2: A, B, A không được gộp"
    print("[PASS] Mục 3: Gộp đơn trùng liền nhau và bẫy A-B-A.")


def test_4_reverse_in_place():
    """Mục 4: Kiểm tra đảo ngược tại chỗ bằng hai chỉ số."""
    orders = [["PC1001", "MOI", 10], ["PC1002", "MOI", 20], ["PC1003", "MOI", 30]]
    ref_id = id(orders)
    reverse_in_place(orders)
    assert id(orders) == ref_id
    assert [o[0] for o in orders] == ["PC1003", "PC1002", "PC1001"]
    print("[PASS] Mục 4: Đảo ngược danh sách tại chỗ.")


def test_5_edge_empty_and_single():
    """Mục 5: Kiểm tra Bẫy 3 — Danh sách rỗng và 1 phần tử."""
    empty = []
    assert drop_cancelled(empty) == 0
    assert merge_duplicates(empty) == 0
    reverse_in_place(empty)
    assert empty == []

    single = [["PC1001", "MOI", 50000]]
    assert drop_cancelled(single) == 0
    assert merge_duplicates(single) == 0
    reverse_in_place(single)
    assert single == [["PC1001", "MOI", 50000]]
    print("[PASS] Mục 5: Danh sách rỗng và một đơn.")


def test_6_performance_200k():
    """Mục 6: Kiểm tra Bẫy 4 — 200.000 đơn, bỏ 100.000 đơn hủy dưới 2 giây."""
    big_orders = [
        [f"PC{i % 10000:04d}", "HUY" if i % 2 == 0 else "MOI", 100000]
        for i in range(200_000)
    ]
    start = time.perf_counter()
    removed = drop_cancelled(big_orders)
    elapsed = time.perf_counter() - start
    assert removed == 100_000
    assert len(big_orders) == 100_000
    assert elapsed < 2.0, f"Quá chậm: {elapsed:.3f}s (yêu cầu < 2.0s)"
    print(f"[PASS] Mục 6: Bẫy 4 — Xử lý 200.000 đơn trong {elapsed:.4f}s.")


def test_7_cli_end_to_end():
    """Mục 7: Chạy tự động main.py với kịch bản mẫu và dữ liệu sai (Bẫy 5)."""
    inputs = "\n".join([
        "4", "2",          # Gộp đơn trùng -> Đã gộp 3 đơn trùng. Còn 6 đơn.
        "3", "pc1005",     # Hủy PC1005 -> Đã hủy 1 đơn.
        "4", "1",          # Bỏ đơn hủy -> Đã bỏ 3 đơn hủy. Còn 3 đơn.
        "4", "3",          # Đảo thứ tự -> Đã đảo thứ tự danh sách.
        "1",               # Xem danh sách đơn
        "2", "sai_ma",     # Nhập mã sai
        "2", "PC1009", "-50",  # Nhập số tiền sai
        "2", "PC1009", "75000",  # Nhận đơn hợp lệ
        "3", "PC9999",     # Hủy đơn không tồn tại
        "4", "9",          # Menu phụ sai
        "9",               # Menu chính sai
        "5",               # Thoát
    ]) + "\n"

    proc = subprocess.run(
        [sys.executable, "main.py"],
        input=inputs,
        text=True,
        capture_output=True,
        check=True,
    )
    out = proc.stdout
    expected_snippets = [
        "===== PHARMACITY - ĐƠN ONLINE TRONG NGÀY =====",
        "1. Bỏ đơn hủy  2. Gộp đơn trùng liền nhau  3. Đảo thứ tự",
        "Đã gộp 3 đơn trùng. Còn 6 đơn.",
        "Đã hủy 1 đơn.",
        "Đã bỏ 3 đơn hủy. Còn 3 đơn.",
        "Đã đảo thứ tự danh sách.",
        "Đã nhận đơn PC1009.",
        "Đã thoát chương trình.",
    ]
    for snippet in expected_snippets:
        assert snippet in out, f"Thiếu thông báo chuẩn trong CLI: {snippet}"
    print("[PASS] Mục 7: Kịch bản tương tác CLI và xử lý lỗi nhập liệu.")


if __name__ == "__main__":
    test_1_sample_and_add_cancel()
    test_2_compact_and_drop_cancelled()
    test_3_merge_duplicates()
    test_4_reverse_in_place()
    test_5_edge_empty_and_single()
    test_6_performance_200k()
    test_7_cli_end_to_end()
    print("
TẤT CẢ 7 MỤC KIỂM THỬ ĐỀU ĐẠT!")
