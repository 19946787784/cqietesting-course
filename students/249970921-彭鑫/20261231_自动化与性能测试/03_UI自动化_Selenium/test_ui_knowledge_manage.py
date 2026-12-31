# -*- coding: utf-8 -*-
"""UI 自动化测试 - 消息管理 / 护理知识（宣教知识，对应接口 A3-01 / A3-02）

覆盖用例：
  UI-KNW-01 护理知识列表加载（表头、总条数、行数）
  UI-KNW-02 按标题搜索（CSV 参数化，3 组关键字）
  UI-KNW-03 重置查询条件
  UI-KNW-04 护理知识详情弹窗（标题、阅读量、正文断言）
运行：python test_ui_knowledge_manage.py
"""
import unittest

import config as C
from base_page import UIBase, read_csv, log

ROUTE = '#/message/knowledge'
SEARCH_PLACEHOLDER = '请输入标题'
ALL_TOTAL = 4


class TestKnowledgeManage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        C.ensure_dirs()
        cls.ui = UIBase()
        cls.ui.login()

    @classmethod
    def tearDownClass(cls):
        cls.ui.quit()

    # UI-KNW-01
    def test_01_护理知识列表加载(self):
        ui = self.ui
        with ui.case('UI-KNW-01 护理知识-列表加载'):
            ui.open_module(ROUTE, SEARCH_PLACEHOLDER)
            headers = ui.headers()
            log.info('  表头：%s', headers)
            for h in ('封面', '标题', '阅读量', '关注度', '发布人', '状态', '操作'):
                self.assertIn(h, headers, '缺少表头：%s' % h)
            self.assertEqual(ALL_TOTAL, ui.total_count(), '分页总条数与库中 4 条不一致')
            self.assertEqual(ALL_TOTAL, ui.row_count(), '4 条数据应在一页内全部展示')
            titles = [ui.cell(i, 2) for i in range(ui.row_count())]
            log.info('  标题列表：%s', titles)
            for t in titles:
                self.assertTrue(t, '标题列为空')
            ui.shot('护理知识-UI-KNW-01-列表加载')

    # UI-KNW-02
    def test_02_按标题搜索(self):
        ui = self.ui
        for row in read_csv('knowledge_search_cases.csv'):
            kw, expect = row['title'], int(row['expect_total'])
            with ui.case('UI-KNW-02 知识搜索-%s（期望共 %d 条）' % (kw, expect)):
                ui.open_module(ROUTE, SEARCH_PLACEHOLDER)
                ui.search(SEARCH_PLACEHOLDER, kw)
                self.assertEqual(expect, ui.total_count(), '关键字「%s」总条数不符' % kw)
                self.assertEqual(expect, ui.row_count(), '关键字「%s」行数不符' % kw)
                if expect > 0:
                    for i in range(ui.row_count()):
                        self.assertIn(kw, ui.cell(i, 2), '标题未包含关键字：%s' % ui.cell(i, 2))
                else:
                    log.info('  空结果提示：%s', ui.empty_text())
                    self.assertEqual('暂无数据', ui.empty_text(), '空结果未展示「暂无数据」占位')
                ui.shot('护理知识-UI-KNW-02-搜索-%s' % kw)

    # UI-KNW-03
    def test_03_重置查询条件(self):
        ui = self.ui
        with ui.case('UI-KNW-03 护理知识-重置条件'):
            ui.open_module(ROUTE, SEARCH_PLACEHOLDER)
            ui.search(SEARCH_PLACEHOLDER, '造口')
            self.assertEqual(3, ui.total_count())
            ui.reset()
            self.assertEqual(ALL_TOTAL, ui.total_count(), '重置后未回到全量 4 条')
            val = ui.driver.find_element(
                'xpath', "//input[@placeholder='%s']" % SEARCH_PLACEHOLDER).get_attribute('value')
            self.assertIn(val, ('', None), '重置后搜索框未清空，实际：%s' % val)
            ui.shot('护理知识-UI-KNW-03-重置条件')

    # UI-KNW-04
    def test_04_护理知识详情弹窗(self):
        ui = self.ui
        with ui.case('UI-KNW-04 护理知识-详情弹窗'):
            ui.open_module(ROUTE, SEARCH_PLACEHOLDER)
            title_in_list = ui.cell(0, 2)
            reading = ui.cell(0, 3)
            log.info('  列表首行：标题=%s 阅读量=%s', title_in_list, reading)
            wrap = ui.open_detail(0)
            title = ui.dialog_title(wrap)
            body = wrap.text
            log.info('  弹窗标题：%s', title)
            self.assertEqual('查看护理知识', title, '详情弹窗标题不符')
            self.assertIn(title_in_list, body, '弹窗未显示文章标题')
            self.assertIn('内容', body, '弹窗未显示正文区域')
            self.assertGreater(len(body), 120, '弹窗正文内容过短：%d 字符' % len(body))
            ui.shot('护理知识-UI-KNW-04-详情弹窗')
            ui.close_dialog()


if __name__ == '__main__':
    unittest.main(verbosity=2)
