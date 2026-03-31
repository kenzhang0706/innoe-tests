import os
import time
import pytest
from steps.project_steps import ProjectSteps
from utils.data_reader import read_csv


def test_create_project(login):
    """chTest1 登录后新建科研项目"""
    auth = login(2)  # chTest1

    # 读取项目测试数据
    csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "test_data", "project_data.csv")
    rows = read_csv(csv_path)
    data = rows[0]

    # 动态生成项目名称，避免重复
    suffix = str(int(time.time()))[-5:]
    data["project_name"] = f"自动化测试项目{suffix}"

    # 新建项目
    project = ProjectSteps(auth.page)
    project.create_project(data)

    # 验证项目出现在列表中
    project.verify_project_in_list(data["project_name"])
    project.project_page.screenshot("create_project_success")

    # 进入详情页并删除项目
    project.delete_project(data["project_name"])
