"""Thứ tự lên máy bay của Vietjet Air: theo nhóm ưu tiên, rồi hàng ghế từ cuối máy bay lên."""

GROUPS = ["Hỗ trợ đặc biệt", "SkyBoss", "Thường"]


def make_passengers():
    """Có sẵn. Dữ liệu mẫu: list hành khách [mã vé, nhóm, ghế] theo thứ tự check-in."""
    return [["VJ1001", "Thường", "12C"], ["VJ1002", "SkyBoss", "2A"], ["VJ1003", "Thường", "31F"],
            ["VJ1004", "Hỗ trợ đặc biệt", "18B"], ["VJ1005", "Thường", "31A"], ["VJ1006", "SkyBoss", "1C"]]


def parse_seat(text):
    """Ghế dạng <hàng 1-40><chữ A-F>, ví dụ 31F; trả (hàng, chữ); sai thì ValueError."""
    err_msg = "Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F"
    if not isinstance(text, str):
        raise ValueError(err_msg)
    s = text.strip().upper()
    if len(s) < 2 or not (s[:-1].isascii() and s[:-1].isdigit()) or s[-1] not in "ABCDEF":
        raise ValueError(err_msg)
    row = int(s[:-1])
    if row < 1 or row > 40:
        raise ValueError(err_msg)
    return row, s[-1]


def group_rank(name):
    """Hạng của nhóm (0, 1, 2), không phân biệt hoa thường; sai thì ValueError."""
    target = name.strip().casefold() if isinstance(name, str) else ""
    for idx, group in enumerate(GROUPS):
        if group.casefold() == target:
            return idx
    raise ValueError("Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường")


def check_in(passengers, ticket, group, seat):
    """Thêm hành khách; trả mã vé đã viết hoa."""
    t = ticket.strip().upper() if isinstance(ticket, str) else ""
    if not (len(t) == 6 and t.startswith("VJ") and t[2:].isascii() and t[2:].isdigit()):
        raise ValueError("Mã vé phải có dạng VJ và 4 chữ số")
    if any(p[0].upper() == t for p in passengers):
        raise ValueError(f"Hành khách đã check-in: {t}")
    rank = group_rank(group)
    canonical_group = GROUPS[rank]
    row, col = parse_seat(seat)
    canonical_seat = f"{row}{col}"
    if any(p[2].upper() == canonical_seat for p in passengers):
        raise ValueError(f"Ghế {canonical_seat} đã có người")
    passengers.append([t, canonical_group, canonical_seat])
    return t


def _boarding_key(passenger):
    row, col = parse_seat(passenger[2])
    return (group_rank(passenger[1]), -row, col)


def boarding_order(passengers):
    """List MỚI theo thứ tự lên máy bay; Insertion sort, không sửa passengers."""
    rows = [p[:] for p in passengers]
    for i in range(1, len(rows)):
        current = rows[i]
        current_key = _boarding_key(current)
        j = i - 1
        while j >= 0 and current_key < _boarding_key(rows[j]):
            rows[j + 1] = rows[j]
            j -= 1
        rows[j + 1] = current
    return rows


def board(passengers, k_text):
    """Mời k khách đầu theo thứ tự lên máy bay (k từ 1 đến số khách đang chờ); xóa họ khỏi danh sách; trả list mã vé."""
    n = len(passengers)
    err_msg = f"Số khách phải từ 1 đến {n}"
    if isinstance(k_text, bool):
        raise ValueError(err_msg)
    if isinstance(k_text, int):
        k = k_text
    elif isinstance(k_text, str):
        try:
            k = int(k_text.strip())
        except ValueError as err:
            raise ValueError(err_msg) from err
    else:
        raise ValueError(err_msg)
    if k < 1 or k > n:
        raise ValueError(err_msg)
    ordered = boarding_order(passengers)
    invited = [p[0] for p in ordered[:k]]
    invited_set = set(invited)
    passengers[:] = [p for p in passengers if p[0] not in invited_set]
    return invited
