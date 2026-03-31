import pytest


@pytest.mark.login
def test_login_admin(login):
    """使用 CSV 第1行数据登录（admin）"""
    auth = login(1)
    auth.dashboard.screenshot("login_success_admin")


def test_login_cyTest1(login):
    auth = login(2)
    auth.dashboard.screenshot("login_success_2")