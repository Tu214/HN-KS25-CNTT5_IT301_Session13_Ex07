"""Gom chuyến đi Xanh SM theo quận cho bảng điều phối khung giờ cao điểm."""


def group_by_district(trips, districts):
    # trips: list các cặp (mã chuyến, quận đón khách); districts: list quận cần hiển thị.
    # Trả dict: mỗi quận trong districts (đúng thứ tự, kể cả quận chưa có chuyến) -> list mã chuyến
    # theo thứ tự trong trips; chuyến ở quận ngoài districts gom vào khóa "Khác" (chỉ có khi có ít nhất một chuyến).
    # Mỗi quận một list RIÊNG: dict.fromkeys(districts, []) sẽ cho mọi khóa dùng chung một list
    groups = {district: [] for district in districts}
    for code, district in trips:
        if district in groups:                # kiểm tra khóa trong dict: O(1), không duyệt list districts
            groups[district].append(code)
        else:
            # setdefault tạo list cho "Khác" ở lần đầu, các lần sau trả lại đúng list đó để append tiếp
            groups.setdefault("Khác", []).append(code)
    return groups


def busiest(groups):
    # Quận có nhiều chuyến nhất; bằng nhau thì lấy quận đứng trước. groups rỗng thì trả None.
    best_district = None
    best_count = -1
    for district, codes in groups.items():
        # Dùng > (không dùng >=): quận đến sau chỉ thắng khi nhiều chuyến hơn hẳn, nên bằng nhau thì giữ quận đứng trước
        if len(codes) > best_count:
            best_district = district
            best_count = len(codes)
    return best_district


if __name__ == "__main__":
    trips = [("CX101", "Ba Đình"), ("CX102", "Cầu Giấy"), ("CX103", "Ba Đình"), ("CX104", "Long Biên"),
             ("CX105", "Cầu Giấy"), ("CX106", "Ba Đình"), ("CX107", "Gia Lâm")]
    groups = group_by_district(trips, ["Ba Đình", "Cầu Giấy", "Hai Bà Trưng"])
    for district in groups:
        print(district, "->", groups[district])
    print("Đông nhất:", busiest(groups))