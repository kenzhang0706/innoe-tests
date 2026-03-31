import os
import time
import allure
from pages.base_page import BasePage
import config as app_config


class ProjectPage(BasePage):
    """科研项目管理页面"""

    # 导航
    NAV_MENU = 'a:has-text("科研项目管理")'
    COMPANY_BUTTON = '.company-list-dropdown-wrapper__text'

    # 列表页按钮
    CREATE_BUTTON = '.el-dialog >> button:has-text("新建")'
    LIST_CREATE_BUTTON = '.ubm-list-header >> button:has-text("新建")'

    # 弹框
    DIALOG = 'div[aria-label="新建"]'
    COMPANY_DIALOG = 'div[aria-label="选择公司"]'
    SUBMIT_BUTTON = 'button:has-text("提交")'
    CANCEL_BUTTON = 'button:has-text("取消")'

    # 列表页 URL 片段
    LIST_URL_FRAGMENT = "ubm_cecchco_project/list"

    @allure.step("ProjectPage.open_list - 打开科研项目列表页")
    def open_list(self):
        """打开科研项目管理列表页"""
        url = f"{app_config.BASE_URL}/ubm/ubm_cecchco_project/ubm_cecchco_project/list/ubm_cecchco_project"
        self.navigate(url)
        self.page.wait_for_load_state("networkidle")

    @allure.step("ProjectPage.switch_company - 切换子公司: {company_name}")
    def switch_company(self, company_name):
        """切换子公司"""
        # 点击公司切换按钮
        btn = self.page.locator(self.COMPANY_BUTTON)
        current_company = btn.text_content().strip()
        if current_company == company_name:
            return  # 已经是目标公司
        btn.click()
        self.page.wait_for_timeout(500)
        # 精确匹配下拉选项
        import re
        self.page.get_by_role("listitem").filter(has_text=re.compile(f"^{company_name}$")).click()
        self.page.wait_for_load_state("networkidle")

    @allure.step("ProjectPage.click_create - 点击新建按钮")
    def click_create(self):
        """点击新建按钮，打开新建表单抽屉"""
        # 先关闭可能存在的升级公告等弹框
        try:
            announce = self.page.locator('div[aria-label="升级公告"]')
            if announce.is_visible():
                announce.locator('button').first.click()
                self.page.wait_for_timeout(500)
        except Exception:
            pass

        # 等待列表区域的新建按钮出现并点击
        create_btn = self.page.locator('.separation-btn-group-wrapper button:has-text("新建")')
        create_btn.wait_for(state="visible", timeout=10000)
        create_btn.click()
        self.page.wait_for_timeout(1000)

        # 如果弹出"选择公司"弹框，处理它
        company_dialog = self.page.locator(self.COMPANY_DIALOG).first
        if company_dialog.is_visible():
            confirm_btn = company_dialog.locator('button:has-text("确定"), button:has-text("确认")')
            if confirm_btn.count() > 0:
                confirm_btn.first.click()
            self.page.wait_for_timeout(1000)

        # 等待新建抽屉打开
        self.page.locator(self.DIALOG).wait_for(state="visible", timeout=15000)

    def _dialog(self):
        """获取当前可见的弹框"""
        return self.page.locator(self.DIALOG)

    def _form_item(self, label_text):
        """根据标签文本定位表单项"""
        return self._dialog().locator(f'.el-form-item:has-text("{label_text}")')

    @allure.step("ProjectPage._fill_text - 填写文本: {label_text}")
    def _fill_text(self, label_text, value):
        """填写文本输入框"""
        item = self._form_item(label_text)
        input_el = item.locator('input:not([readonly])').first
        input_el.click()
        input_el.fill(value)

    @allure.step("ProjectPage._fill_textarea - 填写多行文本: {label_text}")
    def _fill_textarea(self, label_text, value):
        """填写多行文本框"""
        item = self._form_item(label_text)
        textarea = item.locator('textarea').first
        textarea.click()
        textarea.fill(value)

    @allure.step("ProjectPage._select_dropdown - 选择下拉: {label_text}")
    def _select_dropdown(self, label_text, option_text=None):
        """选择下拉框选项，option_text=None 则选第一个"""
        item = self._form_item(label_text)
        input_el = item.locator('input').first
        input_el.click()
        self.page.wait_for_timeout(800)

        dropdown = self.page.locator('.el-select-dropdown__item:visible')
        if option_text:
            dropdown = self.page.locator(f'.el-select-dropdown__item:visible:has-text("{option_text}")')

        dropdown.first.wait_for(state="visible", timeout=5000)
        dropdown.first.click()
        self.page.wait_for_timeout(300)

    @allure.step("ProjectPage._select_person - 选择人员: {label_text} - {person_name}")
    def _select_person(self, label_text, person_name=None):
        """选择人员 — 远程搜索下拉（advance-search__remote-select）"""
        item = self._form_item(label_text)
        input_el = item.locator('input').first
        input_el.click()
        self.page.wait_for_timeout(500)

        # 清空后逐字符输入，触发 Vue 的远程搜索
        input_el.fill("")
        input_el.press_sequentially(person_name or "", delay=100)
        self.page.wait_for_timeout(1500)

        # 选择下拉中匹配的第一项
        dropdown = self.page.locator('.el-select-dropdown:not([style*="display: none"]) .el-select-dropdown__item').filter(has_text=person_name)
        dropdown.first.wait_for(state="visible", timeout=5000)
        dropdown.first.click()
        self.page.wait_for_timeout(300)

    @allure.step("ProjectPage._fill_date - 填写日期: {label_text}")
    def _fill_date(self, label_text, date_str=None):
        """填写日期选择器，date_str 格式 YYYY-MM-DD，None 则选今天"""
        item = self._form_item(label_text)
        input_el = item.locator('input').first
        input_el.click()
        self.page.wait_for_timeout(500)

        if date_str:
            input_el.fill(date_str)
            self.page.keyboard.press("Enter")
        else:
            # 点击"今天"按钮
            today_btn = self.page.locator('.el-picker-panel:visible .el-picker-panel__footer button:has-text("今天")')
            if today_btn.count() > 0:
                today_btn.first.click()
            else:
                # 点击当前高亮的日期
                current = self.page.locator('.el-picker-panel:visible .el-date-table td.today').first
                current.click()
        self.page.wait_for_timeout(300)

    @allure.step("ProjectPage._upload_file - 上传文件")
    def _upload_file(self, file_path):
        """上传文件"""
        dialog = self._dialog()
        upload_input = dialog.locator('input[type="file"]')
        upload_input.set_input_files(file_path)
        self.page.wait_for_timeout(1000)

    @allure.step("ProjectPage.fill_form - 填写新建项目表单")
    def fill_form(self, data):
        """填写新建项目表单"""
        # 文本字段
        self._fill_text("编号", data["project_code"])
        self._fill_text("项目名称", data["project_name"])

        # 下拉选择
        self._select_dropdown("项目类别", "研究类")

        # 提案人
        self._select_person("提案人", "彩虹合肥测试员1")

        # 文本字段
        self._fill_text("提案人电话", data["phone"])
        self._fill_text("提案人邮箱", data["email"])

        # 下拉选择（选第一个）
        self._select_dropdown("提案部门")
        self._select_person("部门领导", "彩虹合肥测试员2")
        self._select_person("分管院长", "彩虹合肥测试员1")

        # 日期
        self._fill_date("提案日")
        self._fill_date("项目开始时间")
        # 项目完成时间选一年后
        next_year = time.strftime("%Y", time.localtime(time.time() + 365 * 86400))
        end_date = f"{next_year}-12-31"
        self._fill_date("项目完成时间", end_date)

        # 文本
        self._fill_text("协作单位", data["collaboration_unit"])

        # 下拉
        self._select_dropdown("立项方向")
        self._select_person("项目主要成员", "彩虹合肥测试员1")
        self._select_dropdown("项目维度")

        # 是否加入项目评估 - 保持默认"否"

        # 人员选择
        self._select_person("科研项目管理员", "彩虹合肥测试员1")
        self._select_dropdown("项目类型-合肥")
        self._select_dropdown("所属公司项目")

        # 多行文本
        self._fill_textarea("立项背景", data["background"])
        self._fill_textarea("项目研制内容", data["content"])
        self._fill_text("年度总体目标", data["goal"])
        self._fill_textarea("技术指标", data["tech_index"])

        # 文件上传
        file_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "test_data", "test_doc.txt")
        self._upload_file(file_path)

        # 选择文档类型（上传文件列表中的级联菜单）
        dialog = self._dialog()
        doc_type_input = dialog.locator('.ps-uploader-file-list input').first
        doc_type_input.click()
        self.page.wait_for_timeout(800)

        # 级联菜单：逐级点选
        panel = self.page.locator('.el-cascader-panel:visible')
        panel.wait_for(state="visible", timeout=5000)
        # 第一级：选第一个节点
        first_level = panel.locator('.el-cascader-menu').first.locator('.el-cascader-node')
        first_level.first.click()
        self.page.wait_for_timeout(500)
        # 第二级：选第一个节点（如果有）
        menus = panel.locator('.el-cascader-menu')
        if menus.count() > 1:
            second_level = menus.nth(1).locator('.el-cascader-node')
            second_level.first.click()
            self.page.wait_for_timeout(500)
            # 第三级：如果还有
            if menus.count() > 2:
                third_level = menus.nth(2).locator('.el-cascader-node')
                third_level.first.click()
                self.page.wait_for_timeout(300)

        # 权属公司 - 已预填，保持默认

    @allure.step("ProjectPage.submit - 提交表单")
    def submit(self):
        """点击提交按钮"""
        self._dialog().locator('button:has-text("提交")').click()
        self.page.wait_for_timeout(1000)

        # 确认发起流程弹框（popup层）
        confirm_btn = self.page.locator('button:has-text("确定"):visible').last
        confirm_btn.wait_for(state="visible", timeout=5000)
        confirm_btn.click()

        # 等待弹框关闭
        try:
            self.page.locator(self.DIALOG).wait_for(state="hidden", timeout=15000)
        except Exception:
            pass
        self.page.wait_for_load_state("networkidle")

    @allure.step("ProjectPage.has_project - 验证项目是否在列表中: {project_name}")
    def has_project(self, project_name):
        """验证列表中是否存在指定项目"""
        self.page.wait_for_timeout(1000)
        return self.page.locator(f'text="{project_name}"').count() > 0

    @allure.step("ProjectPage.open_project - 打开项目详情: {project_name}")
    def open_project(self, project_name):
        """点击项目名称链接进入详情页"""
        link = self.page.locator(f'text="{project_name}"').first
        link.click()
        self.page.wait_for_load_state("networkidle")
        self.page.wait_for_timeout(1000)

    @allure.step("ProjectPage.delete_project - 删除项目")
    def delete_project(self):
        """在详情页点击右上角功能键 → 删除 → 确定"""
        # 点击右上角功能图标按钮
        func_btn = self.page.locator('.detail-header__top-actions button').first
        func_btn.wait_for(state="visible", timeout=5000)
        func_btn.click()
        self.page.wait_for_timeout(500)

        # 从菜单中点击删除
        delete_btn = self.page.locator('.el-dropdown-menu__item:has-text("删除")')
        delete_btn.wait_for(state="visible", timeout=5000)
        delete_btn.click()
        self.page.wait_for_timeout(500)

        # 确认删除弹框
        confirm_btn = self.page.locator('.el-message-box__btns button:has-text("确定")')
        confirm_btn.wait_for(state="visible", timeout=5000)
        confirm_btn.click()
        self.page.wait_for_load_state("networkidle")
        self.page.wait_for_timeout(1000)
