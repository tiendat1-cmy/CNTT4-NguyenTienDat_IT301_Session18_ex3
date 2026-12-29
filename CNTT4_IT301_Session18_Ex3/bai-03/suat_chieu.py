"""Lịch suất chiếu Galaxy Cinema: xếp theo giờ hoặc theo ghế trống, thêm suất, đặt vé."""


def make_shows():
    """Có sẵn. Dữ liệu mẫu: list các suất [mã suất, tên phim, giờ HH:MM, số ghế trống]."""
    return [["S1", "Mắt Biếc 2", "19:30", 42], ["S2", "Lật Mặt 8", "09:15", 120], ["S3", "Mắt Biếc 2", "14:00", 5],
            ["S4", "Hoạt hình Tí Hon", "10:45", 0], ["S5", "Lật Mặt 8", "21:50", 42]]


def check_time(text):
    """Giờ dạng HH:MM từ 08:00 đến 23:59; trả chuỗi đã bỏ khoảng trắng."""
    cleaned_time = text.strip()
    error_msg = "Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59"

    # Kiểm tra đúng định dạng 5 ký tự HH:MM với chữ số ASCII
    if len(cleaned_time) != 5 or cleaned_time[2] != ":":
        raise ValueError(error_msg)

    hour_part = cleaned_time[:2]
    minute_part = cleaned_time[3:]
    if not (hour_part.isascii() and hour_part.isdigit() and minute_part.isascii() and minute_part.isdigit()):
        raise ValueError(error_msg)

    hour = int(hour_part)
    minute = int(minute_part)
    if not (8 <= hour <= 23 and 0 <= minute <= 59):
        raise ValueError(error_msg)

    return cleaned_time


def find_show(shows, code):
    """Suất có mã code (không phân biệt hoa thường); không có thì ValueError."""
    normalized_code = code.strip().upper()
    for show in shows:
        if show[0].upper() == normalized_code:
            return show
    raise ValueError(f"Không có suất {normalized_code}")


def add_show(shows, code, film, time_text, seats_text):
    """Thêm suất; trả mã suất."""
    normalized_code = code.strip().upper()
    # Kiểm tra mã suất rỗng hoặc đã tồn tại
    if not normalized_code or any(show[0].upper() == normalized_code for show in shows):
        raise ValueError(f"Mã suất trống hoặc đã có: {normalized_code}")

    film_name = film.strip()
    if not film_name:
        raise ValueError("Tên phim không được để trống")

    valid_time = check_time(time_text)

    # Kiểm tra số ghế trống là số nguyên từ 0 đến 200
    seats_str = str(seats_text).strip()
    try:
        seats = int(seats_str)
    except ValueError:
        raise ValueError("Số ghế phải là số nguyên từ 0 đến 200")

    if not (0 <= seats <= 200):
        raise ValueError("Số ghế phải là số nguyên từ 0 đến 200")

    shows.append([normalized_code, film_name, valid_time, seats])
    return normalized_code


def _comes_before(show_a, show_b, mode):
    """Kiểm tra suất show_a có đứng trước show_b theo chế độ mode hay không."""
    code_a = show_a[0].upper()
    code_b = show_b[0].upper()

    if mode == "gio":
        # Xếp theo giờ chiếu tăng dần; cùng giờ thì theo mã suất tăng dần
        return (show_a[2], code_a) < (show_b[2], code_b)
    if mode == "ghe":
        # Xếp theo số ghế trống giảm dần; cùng số ghế thì theo mã suất tăng dần
        return (-show_a[3], code_a) < (-show_b[3], code_b)

    raise ValueError("Chế độ sắp xếp không hợp lệ")


def sort_shows(shows, mode):
    """(list MỚI đã xếp, số lượt) bằng Bubble sort có cờ; mode "gio": giờ tăng dần, "ghe": ghế trống giảm dần; cùng khóa theo mã."""
    if mode not in ("gio", "ghe"):
        raise ValueError("Chế độ sắp xếp không hợp lệ")

    # Tạo bản chép để không làm thay đổi lịch gốc
    copied_shows = [show[:] for show in shows]
    total = len(copied_shows)
    passes = 0

    for i in range(total - 1):
        swapped = False
        passes += 1
        for j in range(total - 1 - i):
            # Nếu phần tử sau cần đứng trước phần tử hiện tại thì hoán đổi
            if _comes_before(copied_shows[j + 1], copied_shows[j], mode):
                copied_shows[j], copied_shows[j + 1] = copied_shows[j + 1], copied_shows[j]
                swapped = True
        # Cờ dừng sớm: nếu không có lần đổi chỗ nào trong lượt thì dừng
        if not swapped:
            break

    return copied_shows, passes


def book(shows, code, qty_text):
    """Đặt qty vé (1 đến 10) cho suất code; trả số ghế còn lại."""
    show = find_show(shows, code)

    qty_str = str(qty_text).strip()
    try:
        qty = int(qty_str)
    except ValueError:
        raise ValueError("Số vé phải từ 1 đến 10")

    if not (1 <= qty <= 10):
        raise ValueError("Số vé phải từ 1 đến 10")

    if qty > show[3]:
        raise ValueError(f"Suất {show[0]} chỉ còn {show[3]} ghế")

    show[3] -= qty
    return show[3]
