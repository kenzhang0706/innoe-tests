import os

BASE_URL = os.getenv("TEST_BASE_URL", "http://10.150.48.60/innoe-web")
LOGIN_URL = f"{BASE_URL}/login?loginType=1"
DASHBOARD_URL = f"{BASE_URL}/dashboard"

# 超时配置（毫秒）
DEFAULT_TIMEOUT = int(os.getenv("TEST_TIMEOUT", "15000"))
NAVIGATION_TIMEOUT = int(os.getenv("TEST_NAV_TIMEOUT", "30000"))

# 浏览器配置：CI 环境自动 headless，本地默认有头模式
_ci = os.getenv("CI", "").lower() in ("true", "1", "yes")
HEADLESS = _ci or os.getenv("HEADLESS", "false").lower() in ("true", "1", "yes")
SLOW_MO = 0 if _ci else int(os.getenv("SLOW_MO", "500"))
