"""Phát hiện nhiều tài khoản khách hàng Xanh SM dùng chung một thiết bị (dấu hiệu lạm dụng khuyến mãi)."""


def shared_devices(logins, limit):
    """Dict thiết bị -> list tài khoản khác nhau (thứ tự gặp lần đầu), chỉ gồm thiết bị có ít nhất limit tài khoản."""
    if limit < 2:
        raise ValueError("Ngưỡng phải từ 2 trở lên")

    accounts_of = {}
    seen_pairs = set()

    for raw_account, raw_device in logins:
        account = raw_account.strip().upper()
        device = raw_device.strip().upper()
        pair = (device, account)

        # Kiểm tra đăng nhập lại trong thời gian trung bình O(1) nhờ set các tuple (device, account)
        if pair in seen_pairs:
            continue

        seen_pairs.add(pair)  # O(1) trung bình
        # Thêm tài khoản vào danh sách của thiết bị, giữ thứ tự gặp lần đầu; tra cứu/chèn dict O(1) trung bình
        if device in accounts_of:
            accounts_of[device].append(account)
        else:
            accounts_of[device] = [account]

    return {
        device: accounts
        for device, accounts in accounts_of.items()
        if len(accounts) >= limit
    }


def suspicious_accounts(logins, limit):
    """List tài khoản (không trùng, thứ tự gặp lần đầu trong kết quả shared_devices) cần khóa khuyến mãi."""
    flagged_devices = shared_devices(logins, limit)
    result = []
    seen_accounts = set()

    for accounts in flagged_devices.values():
        for account in accounts:
            # Kiểm tra tài khoản đã được thêm chưa trong O(1) trung bình để tránh trùng lặp
            if account not in seen_accounts:
                seen_accounts.add(account)
                result.append(account)

    return result


def alert_lines(logins, limit):
    """Các dòng cảnh báo gửi nhóm chống gian lận."""
    flagged_devices = shared_devices(logins, limit)
    if not flagged_devices:
        return ["Không có thiết bị đáng ngờ"]

    return [
        f"Thiết bị {device}: {len(accounts)} tài khoản ({', '.join(accounts)})"
        for device, accounts in flagged_devices.items()
    ]


if __name__ == "__main__":
    logins = [("KH001", "dev-a1"), ("KH002", "DEV-B7"), ("KH003", "DEV-A1"), ("KH001", "DEV-A1"),
              ("KH004", "DEV-A1 "), ("KH005", "DEV-C3"), ("KH002", "DEV-C3"), ("kh006", "DEV-B7"), ("KH005", "DEV-B7")]
    for line in alert_lines(logins, 3):
        print(line)
    print("Khóa khuyến mãi (ngưỡng 2):", suspicious_accounts(logins, 2))
    try:
        shared_devices(logins, 1)
    except ValueError as error:
        print("Ngưỡng 1:", error)
