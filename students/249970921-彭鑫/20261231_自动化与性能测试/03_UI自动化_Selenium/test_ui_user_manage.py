# -*- coding: utf-8 -*-
"""UI 自动化测试 - 系统管理 / 用户管理（对应接口 A1-02 / A1-03）

覆盖用例：
  UI-USER-01 用户列表加载（表头、总条数、每页行数）
  UI-USER-02 用户列表翻页（页码 2 生效、数据刷新）
  UI-USER-03 按用户名搜索（CSV 参数化，4 组关键字）
  UI-USER-04 重置查询条件（回到全量 32 条、输入框清空）
  UI-USER-05 用户详情弹窗（弹窗标题与内容断言）
运行：python test_ui_user_manage.py
"""
import unittest

import config as C
from base_page import UIBase, read_csv, log

ROUTE = '#/mamagement/users'
SEARCH_PLACEHOLDER = '请输入用户名'
ALL_TOTAL = 32


class TestUserManage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        C.ensure_dirs()
        cls.ui = UIBase()
        cls.ui.login()

    @classmethod
    def tearDownClass(cls):
        cls.ui.quit()

    # UI-USER-01
    def test_01_用户列表加载(self):
        ui = self.ui
        with ui.case('UI-USER-01 用户管理-列表加载'):
            ui.open_module(ROUTE, SEARCH_PLACEHOLDER)
            headers = ui.headers()
            log.info('  表头：%s', headers)
            for h in ('头像', '用户名', '所属医院', '电话号码', '角色', '状态', '操作'):
                self.assertIn(h, headers, '缺少表头：%s' % h)
            self.assertEqual(ALL_TOTAL, ui.total_count(), '分页总条数与库中 32 条不一致')
            self.assertEqual(10, ui.row_count(), '默认每页应显示 10 行')
            ui.shot('用户管理-UI-USER-01-列表加载')

    # UI-USER-02
    def test_02_用户列表翻页(self):
        ui = self.ui
        with ui.case('UI-USER-02 用户管理-列表翻页'):
            ui.open_module(ROUTE, SEARCH_PLACEHOLDER)
            first = ui.row_texts()
            self.assertTrue(ui.click_pager(2), '点击页码 2 后数据未刷新')
            second = ui.row_texts()
            self.assertEqual(2, ui.current_page(), '当前页码不是 2')
            self.assertEqual(10, ui.row_count(), '第 2 页应有 10 行')
            self.assertNotEqual(first, second, '翻页后数据未变化')
            log.info('  第1页首行：%s', first[0])
            log.info('  第2页首行：%s', second[0])
            ui.shot('用户管理-UI-USER-02-第二页')

    # UI-USER-03
    def test_03_按用户名搜索(self):
        ui = self.ui
        for row in read_csv('user_search_cases.csv'):
            kw, expect = row['keyword'], int(row['expect_total'])
            with ui.case('UI-USER-03 用户搜索-%s（期望共 %d 条）' % (kw, expect)):
                ui.open_module(ROUTE, SEARCH_PLACEHOLDER)
                ui.search(SEARCH_PLACEHOLDER, kw)
                self.assertEqual(expect, ui.total_count(), '关键字「%s」总条数不符' % kw)
                self.assertEqual(min(10, expect), ui.row_count(), '关键字「%s」行数不符' % kw)
                if expect > 0:
                    for text in ui.row_texts():
                        self.assertIn(kw, text, '返回行未包含关键字：%s' % text)
                else:
                    log.info('  空结果提示：%s', ui.empty_text())
                    self.assertEqual('暂无数据', ui.empty_text(), '空结果未展示「暂无数据」占位')
                ui.shot('用户管理-UI-USER-03-搜索-%s' % kw)

    # UI-USER-04
    def test_04_重置查询条件(self):
        ui = self.ui
        with ui.case('UI-USER-04 用户管理-重置条件'):
            ui.open_module(ROUTE, SEARCH_PLACEHOLDER)
            ui.search(SEARCH_PLACEHOLDER, '护士')
            self.assertEqual(7, ui.total_count())
            ui.reset()
            self.assertEqual(ALL_TOTAL, ui.total_count(), '重置后未回到全量 32 条')
            val = ui.driver.find_element(
                'xpath', "//input[@placeholder='%s']" % SEARCH_PLACEHOLDER).get_attribute('value')
            self.assertIn(val, ('', None), '重置后搜索框未清空，实际：%s' % val)
            ui.shot('用户管理-UI-USER-04-重置条件')

    # UI-USER-05
    def test_05_用户详情弹窗(self):
        ui = self.ui
        with ui.case('UI-USER-05 用户管理-详情弹窗'):
            ui.open_module(ROUTE, SEARCH_PLACEHOLDER)
            ui.search(SEARCH_PLACEHOLDER, '护士')
            first_row = ui.row_texts()[0]
            user_name = first_row.split('|')[0]
            wrap = ui.open_detail(0)
            title = ui.dialog_title(wrap)
            body = wrap.text
            log.info('  弹窗标题：%s', title)
            log.info('  弹窗内容：%s', body.replace('\n', ' / ')[:200])
            self.assertTrue(title, '详情弹窗标题为空')
            self.assertIn(user_name, body, '弹窗内容未显示当前行用户名：%s' % user_name)
            ui.shot('用户管理-UI-USER-05-详情弹窗')
            ui.close_dialog()


if __name__ == '__main__':
    unittest.main(verbosity=2)
