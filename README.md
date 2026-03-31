# innoe-tests - 科研项目管理系统 E2E 自动化测试

基于 Pytest + Playwright + Allure 的端到端自动化测试项目。

## 项目结构

```
innoe-tests/
├── config.py                # 全局配置（URL、超时、浏览器参数）
├── conftest.py              # Pytest fixtures、hooks、Allure 集成
├── pytest.ini               # Pytest 配置
├── Jenkinsfile              # Jenkins Pipeline 定义
├── pages/                   # Page Object 层
│   ├── base_page.py         # 页面基类（导航、填写、点击、截图）
│   ├── login_page.py        # 登录页
│   ├── dashboard_page.py    # 首页/仪表盘
│   └── project_page.py      # 科研项目管理页
├── steps/                   # 业务步骤层
│   ├── auth_steps.py        # 登录/登出流程
│   └── project_steps.py     # 项目创建/验证/删除流程
├── tests/                   # 测试用例
│   ├── test_login.py        # 登录测试
│   └── test_create_project.py  # 创建项目测试
├── test_data/               # 测试数据
│   ├── login_users.csv      # 登录账号
│   ├── project_data.csv     # 项目表单数据
│   └── test_doc.txt         # 上传测试文件
├── auth/                    # 登录态缓存（自动生成，无需提交）
├── screenshots/             # 截图目录
├── allure-results/          # Allure 原始数据（自动生成）
└── allure-report/           # Allure HTML 报告（自动生成）
```

## 环境准备

### 1. Python 依赖

```bash
pip install pytest playwright allure-pytest pytest-html
```

### 2. 安装浏览器

```bash
playwright install chromium
```

### 3. Allure CLI（用于生成报告）

```bash
npm install -g allure-commandline
```

需要 Java 运行环境（JDK 11+）。

## 本地执行

### 基本执行

```bash
# 运行所有测试
python -m pytest

# 运行单个测试文件
python -m pytest tests/test_create_project.py

# 运行单个测试用例
python -m pytest tests/test_create_project.py::test_create_project
```

### 命令行参数

| 参数 | 说明 | 默认值 | 示例 |
|------|------|--------|------|
| `--target-url` | 被测系统 URL | `http://10.150.48.60/innoe-web` | `--target-url http://192.168.1.100/innoe-web` |
| `--browser-mode` | 浏览器模式 | 本地 headed，CI headless | `--browser-mode headless` |
| `--browser-engine` | 浏览器引擎 | `chromium` | `--browser-engine firefox` |
| `-v` | 详细输出 | - | `-v` |
| `--tb=short` | 简短错误堆栈 | - | `--tb=short` |
| `-k` | 按名称过滤用例 | - | `-k "login"` |

### 使用示例

```bash
# 指定测试环境 URL，有头模式运行
python -m pytest --target-url http://192.168.1.100/innoe-web --browser-mode headed

# 无头模式运行，使用 Firefox
python -m pytest --browser-mode headless --browser-engine firefox

# 只运行登录相关测试
python -m pytest tests/test_login.py -v
```

### 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `TEST_BASE_URL` | 被测系统 URL | `http://10.150.48.60/innoe-web` |
| `TEST_TIMEOUT` | 默认操作超时（ms） | `15000` |
| `TEST_NAV_TIMEOUT` | 页面导航超时（ms） | `30000` |
| `HEADLESS` | 是否无头模式 | `false` |
| `SLOW_MO` | 操作间隔延迟（ms） | `500`（CI 环境为 `0`） |
| `CI` | 是否 CI 环境 | `false` |
| `JAVA_HOME` | Java 路径（Allure 需要） | `C:\jdk-25.0.1` |

## 查看报告

### Allure 报告

测试结束后自动生成 Allure 报告，打开方式：

```bash
allure open allure-report
```

报告包含：
- **Overview** — 总览、通过率、趋势图
- **Suites** — 按测试套件分组
- **Behaviors** — 按功能分组
- **Categories** — 按缺陷类型分类（元素定位失败、断言失败等）
- **Timeline** — 执行时间线
- **Environment** — 运行环境信息（URL、Python 版本、浏览器等）
- **Executors** — 执行器信息（本地/Jenkins）
- **Trend** — 历史趋势（需多次运行积累数据）

每个测试用例详情中可以看到：
- Steps 层和 Pages 层的完整调用链（通过 `@allure.step` 装饰器）
- 失败时的页面截图
- 错误详情（完整堆栈信息）

### pytest-html 报告

同时生成 `report.html`，可直接用浏览器打开，适合快速查看结果。

## Jenkins 集成

### 前置条件

1. Jenkins 节点安装 Python 3.12+、Node.js、JDK 11+
2. 安装 Jenkins 插件：**Allure Jenkins Plugin**
3. Jenkins 全局工具配置中添加 Allure Commandline

### Pipeline 配置

项目根目录已包含 `Jenkinsfile`，创建 Pipeline 任务时选择 "Pipeline script from SCM" 即可。

Pipeline 流程：
1. **安装依赖** — pip install + playwright install
2. **运行 E2E 测试** — pytest 执行所有测试
3. **生成报告** — Allure 插件自动生成并展示报告
4. **归档截图** — 失败截图作为构建产物保存

### Jenkinsfile 关键配置

```groovy
pipeline {
    agent any

    environment {
        CI = 'true'                                    // 自动启用 headless 模式
        TEST_BASE_URL = 'http://10.150.48.60/innoe-web' // 被测环境
        JAVA_HOME = 'C:\\jdk-25.0.1'
    }

    stages {
        stage('安装依赖') {
            steps {
                bat '''
                    python -m pip install --upgrade pip
                    pip install pytest playwright allure-pytest
                    playwright install chromium
                '''
            }
        }

        stage('运行E2E测试') {
            steps {
                bat 'python -m pytest tests/ -v --tb=short --alluredir=allure-results --clean-alluredir'
            }
        }
    }

    post {
        always {
            allure includeProperties: false,
                   results: [[path: 'allure-results']]
            archiveArtifacts artifacts: 'screenshots/**', allowEmptyArchive: true
        }
    }
}
```

### 自定义测试环境

在 Jenkins 任务中修改 `TEST_BASE_URL` 环境变量即可切换测试环境：

```groovy
environment {
    TEST_BASE_URL = 'http://staging.example.com/innoe-web'
}
```

或通过参数化构建：

```groovy
parameters {
    string(name: 'TARGET_URL', defaultValue: 'http://10.150.48.60/innoe-web', description: '被测系统 URL')
}

stages {
    stage('运行E2E测试') {
        steps {
            bat "python -m pytest tests/ --target-url ${params.TARGET_URL} -v --alluredir=allure-results"
        }
    }
}
```

## 架构说明

项目采用三层架构：

```
tests/（测试用例）→ steps/（业务步骤）→ pages/（页面操作）
```

- **tests/** — 测试用例，只关心业务流程，不涉及页面细节
- **steps/** — 业务步骤编排，组合多个页面操作完成一个业务流程
- **pages/** — Page Object，封装页面元素定位和操作

所有层的方法都通过 `@allure.step("ClassName.method - 描述")` 装饰，Allure 报告中可看到完整调用链。

## 测试数据

- `test_data/login_users.csv` — 登录账号密码
- `test_data/project_data.csv` — 项目表单填写数据
- 项目名称自动追加时间戳后5位，避免重复

## 常见问题

**Q: 测试报 session 过期怎么办？**
A: 每次 pytest 启动会自动清理 `auth/` 下的旧 session 文件，重新登录。

**Q: 本地运行看不到浏览器窗口？**
A: 确认没有设置 `HEADLESS=true` 或 `CI=true`，或显式指定 `--browser-mode headed`。

**Q: Allure 报告打不开？**
A: 确认已安装 allure-commandline（`npm install -g allure-commandline`）和 JDK。

**Q: Trend 图表没有数据？**
A: Trend 需要多次运行积累历史数据，首次运行只有一个数据点。
