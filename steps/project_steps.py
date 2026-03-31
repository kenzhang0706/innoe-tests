import allure
from pages.project_page import ProjectPage
from steps.auth_steps import AuthSteps


class ProjectSteps:
    """科研项目管理业务流程"""

    def __init__(self, page):
        self.page = page
        self.project_page = ProjectPage(page)

    @allure.step("ProjectSteps.create_project - 创建科研项目")
    def create_project(self, data, company="彩虹"):
        """完整的新建项目流程：打开列表 → 切换公司 → 新建 → 填表 → 提交"""
        self.project_page.open_list()
        self.project_page.switch_company(company)
        self.project_page.click_create()
        self.project_page.fill_form(data)
        self.project_page.submit()

    @allure.step("ProjectSteps.verify_project_in_list - 验证项目出现在列表中: {project_name}")
    def verify_project_in_list(self, project_name):
        """验证项目出现在列表中"""
        assert self.project_page.has_project(project_name), f"项目 '{project_name}' 未出现在列表中"

    @allure.step("ProjectSteps.delete_project - 删除项目: {project_name}")
    def delete_project(self, project_name):
        """进入项目详情并删除"""
        self.project_page.open_project(project_name)
        self.project_page.delete_project()
