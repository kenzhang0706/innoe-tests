import allure
from pages.base_page import BasePage
from config import LOGIN_URL


class LoginPage(BasePage):
    # 定位器
    USERNAME_INPUT = 'input[placeholder="账号"]'
    PASSWORD_INPUT = 'input[placeholder="密码"]'
    LOGIN_BUTTON = 'button:has-text("登录")'

    @allure.step("LoginPage.open - 打开登录页")
    def open(self):
        self.navigate(LOGIN_URL)
        return self

    @allure.step("LoginPage.login - 输入账号密码并登录")
    def login(self, username, password):
        self.fill(self.USERNAME_INPUT, username)
        self.fill(self.PASSWORD_INPUT, password)
        self.click(self.LOGIN_BUTTON)

    @allure.step("LoginPage.get_error_message - 获取登录错误提示")
    def get_error_message(self):
        """获取登录失败的错误提示"""
        selectors = [".el-message__content", ".el-form-item__error", ".el-message"]
        for sel in selectors:
            if self.is_visible(sel, timeout=3000):
                return self.get_text(sel)
        return None

    def is_on_login_page(self):
        return "login" in self.get_url()
