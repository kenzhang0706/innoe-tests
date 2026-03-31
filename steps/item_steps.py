class ItemSteps:
    """条目管理业务流程"""

    def __init__(self, page):
        self.page = page
        # TODO: 后续添加 ItemPage
        # from pages.item_page import ItemPage
        # self.item_page = ItemPage(page)

    def create_item(self, name, **kwargs):
        """创建条目"""
        raise NotImplementedError("待实现 ItemPage 后补充")

    def edit_item(self, name, **kwargs):
        """编辑条目"""
        raise NotImplementedError("待实现 ItemPage 后补充")

    def delete_item(self, name):
        """删除条目"""
        raise NotImplementedError("待实现 ItemPage 后补充")
