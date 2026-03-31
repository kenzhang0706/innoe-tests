import allure
from pages.base_page import BasePage


class DashboardPage(BasePage):
    GREETING_TEXT = 'text="你好，"'
    AVATAR_WRAPPER = '.avatar-wrapper.el-dropdown-selfdefine'
    LOGOUT_BUTTON = 'text=退出系统'
    CONFIRM_BUTTON = '.el-message-box__btns button:has-text("确定")'

    @allure.step("DashboardPage.is_logged_in - 检查是否已登录")
    def is_logged_in(self):
        """检查是否已登录成功"""
        try:
            for _ in range(30):
                self.page.wait_for_timeout(500)
                url = self.page.url
                if "/dashboard" in url and "login" not in url:
                    return True
            return False
        except Exception:
            return False

    @allure.step("DashboardPage.get_greeting - 获取问候语")
    def get_greeting(self):
        """获取问候语文本，如 '你好，admin'"""
        locator = self.page.locator("text=你好，")
        try:
            locator.first.wait_for(state="visible", timeout=10000)
            return locator.first.text_content()
        except Exception:
            return None

    @allure.step("DashboardPage.click_user_menu - 悬停用户头像菜单")
    def click_user_menu(self):
        """悬停右上角头像，触发下拉菜单"""
        self.page.locator(self.AVATAR_WRAPPER).hover()

    @allure.step("DashboardPage.click_logout - 点击退出系统")
    def click_logout(self):
        """点击退出系统，并确认弹框"""
        self.page.locator(self.LOGOUT_BUTTON).wait_for(state="visible", timeout=5000)
        self.click(self.LOGOUT_BUTTON)
        self.page.locator(self.CONFIRM_BUTTON).wait_for(state="visible", timeout=5000)
        self.page.locator(self.CONFIRM_BUTTON).click()
