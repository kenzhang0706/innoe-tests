import os
import allure
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage

AUTH_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "auth")


class AuthSteps:
    """登录/登出业务流程"""

    def __init__(self, page):
        self.page = page
        self.login_page = LoginPage(page)
        self.dashboard = DashboardPage(page)
        self._username = None
        self._password = None

    @allure.step("AuthSteps.login - 登录: {username}")
    def login(self, username, password):
        """执行登录操作"""
        self._username = username
        self._password = password
        self.login_page.open()
        self.login_page.login(username, password)

    @allure.step("AuthSteps.login_and_verify - 登录并验证: {username}")
    def login_and_verify(self, username, password):
        """登录并验证成功，同时注册 session 过期自动恢复"""
        self.login(username, password)
        assert self.dashboard.is_logged_in(), f"用户 {username} 登录后未跳转到 dashboard"
        greeting = self.dashboard.get_greeting()
        assert greeting is not None, f"用户 {username} 登录后未显示问候语"
        # 注册自动恢复回调
        self.login_page.set_relogin_callback(self._relogin)
        self.dashboard.set_relogin_callback(self._relogin)
        return greeting

    def _relogin(self):
        """session 过期时自动重新登录并更新 session 文件"""
        if self._username and self._password:
            self.login_page.open()
            self.login_page.login(self._username, self._password)
            self.dashboard.is_logged_in()
            # 更新 session 文件
            state_file = os.path.join(AUTH_DIR, f"{self._username}.json")
            self.page.context.storage_state(path=state_file)

    @allure.step("AuthSteps.login_expect_fail - 登录失败验证: {username}")
    def login_expect_fail(self, username, password):
        """登录并验证失败"""
        self.login(username, password)
        assert self.login_page.is_on_login_page(), "登录失败场景但离开了登录页"

    @allure.step("AuthSteps.logout - 登出")
    def logout(self):
        """执行登出操作"""
        self.dashboard.click_user_menu()
        self.dashboard.click_logout()
        assert self.login_page.is_on_login_page(), "登出后未跳转到登录页"
