import csv
import os


def read_csv(file_path):
    """读取 CSV 文件，返回 list[dict]"""
    data = []
    with open(file_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            data.append(dict(row))
    return data


def read_login_test_data():
    """读取登录测试数据"""
    csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "test_data", "login_users.csv")
    rows = read_csv(csv_path)
    # 转为 pytest parametrize 格式: [(username, password, role, expected), ...]
    result = []
    for row in rows:
        result.append((
            row.get("username", ""),
            row.get("password", ""),
            row.get("role", ""),
            row.get("expected_result", "fail"),
        ))
    return result
