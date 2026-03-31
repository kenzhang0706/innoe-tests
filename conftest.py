import os
import sys
import platform
import subprocess
import pytest
import allure
from playwright.sync_api import sync_playwright
import config as app_config
from steps.auth_steps import AuthSteps
from utils.data_reader import read_csv

JAVA_HOME = os.getenv("JAVA_HOME", r"C:\jdk-25.0.1")
NPM_GLOBAL = os.path.join(os.environ.get("APPDATA", ""), "npm")
ALLURE_RESULTS = os.path.join(os.path.dirname(__file__), "allure-results")
ALLURE_REPORT = os.path.join(os.path.dirname(__file__), "allure-report")
AUTH_DIR = os.path.join(os.path.dirname(__file__), "auth")

# 追踪当前活跃的 page，用于失败截图
_current_page = None


def pytest_addoption(parser):
    parser.addoption("--target-url", action="store", default=None, help="被测系统 URL，如 http://10.150.48.60/innoe-web")
    parser.addoption("--browser-mode", action="store", default=None, choices=["headed", "headless"], help="浏览器模式: headed(有窗口) / headless(无窗口)")
    parser.addoption("--browser-engine", action="store", default="chromium", choices=["chromium", "firefox", "webkit"], help="浏览器引擎: chromium / firefox / webkit")


def pytest_configure(config):
    """根据命令行参数动态覆盖 config"""
    base_url = config.getoption("--target-url", default=None)
    if base_url:
        app_config.BASE_URL = base_url.rstrip("/")
        app_config.LOGIN_URL = f"{app_config.BASE_URL}/login?loginType=1"
        app_config.DASHBOARD_URL = f"{app_config.BASE_URL}/dashboard"

    browser_mode = config.getoption("--browser-mode", default=None)
    if browser_mode == "headed":
        app_config.HEADLESS = False
    elif browser_mode == "headless":
        app_config.HEADLESS = True


@pytest.fixture(scope="session")
def browser(request):
    """启动浏览器，整个测试会话共享"""
    # 清理旧 session，强制重新登录
    if os.path.exists(AUTH_DIR):
        for f in os.listdir(AUTH_DIR):
            if f.endswith(".json"):
                os.remove(os.path.join(AUTH_DIR, f))

    pw = sync_playwright().start()
    engine = request.config.getoption("--browser-engine")
    launcher = getattr(pw, engine)
    browser = launcher.launch(headless=app_config.HEADLESS, slow_mo=app_config.SLOW_MO)
    yield browser
    browser.close()
    pw.stop()


@pytest.fixture
def page(browser):
    """每个测试用例创建新的页面"""
    context = browser.new_context()
    page = context.new_page()
    yield page
    page.close()
    context.close()


@pytest.fixture
def login(browser):
    """通用登录方法，自动复用 storage state，避免重复登录"""
    csv_path = os.path.join(os.path.dirname(__file__), "test_data", "login_users.csv")
    rows = read_csv(csv_path)
    contexts = []

    def _login(row_index: int = 1) -> AuthSteps:
        global _current_page
        idx = row_index - 1
        if idx < 0 or idx >= len(rows):
            raise ValueError(f"行号 {row_index} 超出范围，CSV 共 {len(rows)} 条数据")
        row = rows[idx]
        username = row["username"]
        state_file = os.path.join(AUTH_DIR, f"{username}.json")

        # 有缓存的 session 文件则直接加载
        if os.path.exists(state_file):
            context = browser.new_context(storage_state=state_file)
            page = context.new_page()
            page.goto(app_config.DASHBOARD_URL, wait_until="domcontentloaded")
            page.wait_for_timeout(3000)
            # 快速判断：如果 URL 包含 login 说明 session 已过期
            if "login" not in page.url:
                auth = AuthSteps(page)
                contexts.append((page, context))
                _current_page = page
                auth._username = username
                auth._password = row["password"]
                auth.login_page.set_relogin_callback(auth._relogin)
                auth.dashboard.set_relogin_callback(auth._relogin)
                return auth
            # session 过期，关闭并重新登录
            page.close()
            context.close()
            os.remove(state_file)

        # 首次登录，保存 session
        context = browser.new_context()
        page = context.new_page()
        auth = AuthSteps(page)
        auth.login_and_verify(username, row["password"])
        context.storage_state(path=state_file)
        contexts.append((page, context))
        _current_page = page
        return auth

    yield _login

    for page, context in contexts:
        page.close()
        context.close()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """测试失败时自动截图并附加到 allure 报告"""
    outcome = yield
    report = outcome.get_result()

    if report.when == "call" and report.failed:
        # 截图
        if _current_page is not None:
            try:
                screenshot = _current_page.screenshot()
                allure.attach(screenshot, name="失败截图", attachment_type=allure.attachment_type.PNG)
            except Exception:
                pass

        # 附加错误信息
        if call.excinfo:
            allure.attach(
                str(call.excinfo.getrepr()),
                name="错误详情",
                attachment_type=allure.attachment_type.TEXT,
            )


def pytest_sessionfinish(session, exitstatus):
    """测试结束后写入 allure 环境信息、分类，并生成报告"""
    import json

    # 1. 写入 environment.properties
    env_props = os.path.join(ALLURE_RESULTS, "environment.properties")
    with open(env_props, "w", encoding="utf-8") as f:
        f.write(f"Base.URL={app_config.BASE_URL}\n")
        f.write(f"Python={sys.version.split()[0]}\n")
        f.write(f"Platform={platform.platform()}\n")
        f.write(f"Browser=chromium\n")
        f.write(f"Headless={app_config.HEADLESS}\n")
        f.write(f"Playwright=0.7.2\n")
        f.write(f"Pytest={pytest.__version__}\n")

    # 2. 写入 categories.json（缺陷分类）
    categories = [
        {
            "name": "元素定位失败",
            "matchedStatuses": ["broken"],
            "messageRegex": ".*TimeoutError.*"
        },
        {
            "name": "断言失败",
            "matchedStatuses": ["failed"],
            "messageRegex": ".*AssertionError.*|.*AssertionError.*"
        },
        {
            "name": "测试缺陷",
            "matchedStatuses": ["failed"]
        },
        {
            "name": "基础设施问题",
            "matchedStatuses": ["broken"]
        }
    ]
    categories_file = os.path.join(ALLURE_RESULTS, "categories.json")
    with open(categories_file, "w", encoding="utf-8") as f:
        json.dump(categories, f, ensure_ascii=False, indent=2)

    # 3. 写入 executor.json（执行器信息）
    executor = {
        "name": os.getenv("BUILD_TAG", "Local"),
        "type": "jenkins" if os.getenv("BUILD_TAG") else "local",
        "buildName": os.getenv("BUILD_DISPLAY_NAME", "local-run"),
        "buildOrder": os.getenv("BUILD_NUMBER", "1"),
        "buildUrl": os.getenv("BUILD_URL", ""),
        "reportName": "Allure Report"
    }
    executor_file = os.path.join(ALLURE_RESULTS, "executor.json")
    with open(executor_file, "w", encoding="utf-8") as f:
        json.dump(executor, f, ensure_ascii=False, indent=2)

    # 4. 保留历史趋势数据（从上次报告复制 history 目录）
    history_src = os.path.join(ALLURE_REPORT, "history")
    history_dst = os.path.join(ALLURE_RESULTS, "history")
    if os.path.exists(history_src):
        import shutil
        if os.path.exists(history_dst):
            shutil.rmtree(history_dst)
        shutil.copytree(history_src, history_dst)

    # 4. 生成 allure 报告
    env = os.environ.copy()
    env["JAVA_HOME"] = JAVA_HOME
    env["PATH"] = os.path.join(JAVA_HOME, "bin") + os.pathsep + NPM_GLOBAL + os.pathsep + env.get("PATH", "")
    try:
        allure_cmd = os.path.join(NPM_GLOBAL, "allure.cmd") if os.name == "nt" else "allure"
        subprocess.run(
            [allure_cmd, "generate", ALLURE_RESULTS, "-o", ALLURE_REPORT, "--clean"],
            env=env,
            check=True,
            capture_output=True,
            text=True,
        )
        print(f"\n✅ Allure 报告已生成: {ALLURE_REPORT}")
        print(f"   查看报告: allure open {ALLURE_REPORT}")
    except FileNotFoundError:
        print("\n⚠️ allure CLI 未找到，跳过报告生成。安装: npm install -g allure-commandline")
    except subprocess.CalledProcessError as e:
        print(f"\n⚠️ Allure 报告生成失败: {e.stderr}")
