import os
from config import DEFAULT_TIMEOUT, NAVIGATION_TIMEOUT


class BasePage:
    def __init__(self, page):
        self.page = page
        self.page.set_default_timeout(DEFAULT_TIMEOUT)
        self.page.set_default_navigation_timeout(NAVIGATION_TIMEOUT)
        self._relogin_callback = None

    def set_relogin_callback(self, callback):
        """设置 session 过期时的重新登录回调"""
        self._relogin_callback = callback

    def _is_session_expired(self):
        """检测是否被踢回登录页"""
        return "login" in self.page.url

    def _recover_session(self, target_url=None):
        """session 过期时自动重新登录并回到目标页面"""
        if self._relogin_callback:
            self._relogin_callback()
            if target_url:
                self.page.goto(target_url, wait_until="domcontentloaded")

    def navigate(self, url):
        self.page.goto(url, wait_until="domcontentloaded")
        if self._is_session_expired():
            self._recover_session(target_url=url)

    def fill(self, selector, value):
        self.page.fill(selector, value)

    def click(self, selector):
        self.page.click(selector)

    def get_text(self, selector):
        return self.page.text_content(selector)

    def is_visible(self, selector, timeout=None):
        try:
            self.page.wait_for_selector(selector, state="visible", timeout=timeout or DEFAULT_TIMEOUT)
            return True
        except Exception:
            return False

    def wait_for_url(self, url_pattern, timeout=None):
        self.page.wait_for_url(url_pattern, timeout=timeout or NAVIGATION_TIMEOUT)

    def get_url(self):
        return self.page.url

    def get_title(self):
        return self.page.title()

    def screenshot(self, name="screenshot"):
        path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "screenshots", f"{name}.png")
        self.page.screenshot(path=path)
        return path
