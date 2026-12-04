"""Nghiệp vụ tính tiền điện bậc thang cho một tổ dân phố, Điện lực EVN Hà Nội.

Mỗi hộ là một list: [mã khách hàng, tên chủ hộ, chỉ số cũ, chỉ số mới] (kWh). Điện tiêu thụ = chỉ số mới - chỉ số cũ.
Bảng giá bậc thang (minh họa, chưa gồm VAT) là list các bộ (số kWh của bậc, đơn giá đồng/kWh); bậc cuối có số kWh None (không giới hạn).
Các hàm tính toán viết bằng ĐỆ QUY, không dùng vòng lặp.
"""

TIERS = [(50, 1893), (50, 1956), (100, 2271), (100, 2860), (100, 3197), (None, 3302)]
SAMPLE_CUSTOMERS = [
    ["PE001", "Nguyễn Văn Hòa", 1200, 1430],
    ["PE002", "Trần Thị Lan", 880, 920],
    ["PE003", "Lê Minh Tâm", 5040, 5440],
    ["PE004", "Đỗ Khánh Vy", 300, 300],
]


def make_customers():
    """Có sẵn. Trả về bản sao danh sách hộ mẫu."""
    return [c[:] for c in SAMPLE_CUSTOMERS]


def money(amount):
    """Có sẵn. 505350 -> "505.350đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def usage(customer):
    """Có sẵn. Số kWh tiêu thụ của một hộ."""
    return customer[3] - customer[2]


def bill(kwh, tiers):
    """Tiền điện (đồng) của kwh kWh theo bảng tiers. Đệ quy trên các bậc, không vòng lặp."""
    # Trường hợp cơ sở: không còn điện để tính hoặc đã hết bậc giá
    if kwh <= 0 or not tiers:
        return 0

    limit, price = tiers[0]
    used_kwh = kwh if limit is None else min(kwh, limit)
    # Phần ghép: tiền của bậc đầu cộng tiền phần kWh còn lại trên các bậc tiếp theo
    return used_kwh * price + bill(kwh - used_kwh, tiers[1:])


def breakdown(kwh, tiers, level=1):
    """List bộ (bậc, số kWh, tiền) cho các bậc có dùng điện, bậc 1 trước. Đệ quy, không vòng lặp."""
    # Trường hợp cơ sở: không còn điện hoặc hết bậc giá thì trả về list rỗng
    if kwh <= 0 or not tiers:
        return []

    limit, price = tiers[0]
    used_kwh = kwh if limit is None else min(kwh, limit)
    current_tier = (level, used_kwh, used_kwh * price)
    return [current_tier] + breakdown(kwh - used_kwh, tiers[1:], level + 1)


def total_bill(customers, tiers):
    """Tổng tiền điện của mọi hộ. Đệ quy trên list hộ, không vòng lặp."""
    # Trường hợp cơ sở: danh sách rỗng có tổng tiền bằng 0
    if not customers:
        return 0

    first_bill = bill(usage(customers[0]), tiers)
    return first_bill + total_bill(customers[1:], tiers)


def top_user(customers):
    """Hộ dùng nhiều kWh nhất; bằng nhau lấy hộ đứng trước; rỗng trả None. Đệ quy, không vòng lặp, không max()."""
    # Trường hợp cơ sở: danh sách rỗng -> None; 1 hộ -> chính hộ đó
    if not customers:
        return None
    if len(customers) == 1:
        return customers[0]

    best_rest = top_user(customers[1:])
    # Dùng '>=' để khi bằng nhau vẫn ưu tiên hộ đứng trước (customers[0])
    if usage(customers[0]) >= usage(best_rest):
        return customers[0]
    return best_rest


def update_reading(customers, code, reading_text):
    """Ghi chỉ số mới cho hộ có mã code, trả về hộ đó. Lỗi (dữ liệu giữ nguyên): "Không có khách hàng <MÃ>",
    "Chỉ số phải là số nguyên không âm", "Chỉ số mới không được nhỏ hơn chỉ số cũ (<cũ>)"."""
    clean_code = code.strip().upper() if isinstance(code, str) else ""
    target_customer = None
    for customer in customers:
        if customer[0] == clean_code:
            target_customer = customer
            break

    if target_customer is None:
        raise ValueError(f"Không có khách hàng {clean_code}")

    try:
        new_reading = int(reading_text.strip())
    except (ValueError, AttributeError):
        raise ValueError("Chỉ số phải là số nguyên không âm")

    if new_reading < 0:
        raise ValueError("Chỉ số phải là số nguyên không âm")

    old_reading = target_customer[2]
    if new_reading < old_reading:
        raise ValueError(f"Chỉ số mới không được nhỏ hơn chỉ số cũ ({old_reading})")

    target_customer[3] = new_reading
    return target_customer
