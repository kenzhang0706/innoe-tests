import os
import datetime


def get_screenshot_path(name=None):
    """生成截图保存路径"""
    base = os.path.join(os.path.dirname(os.path.dirname(__file__)), "screenshots")
    os.makedirs(base, exist_ok=True)
    if not name:
        name = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(base, f"{name}.png")
