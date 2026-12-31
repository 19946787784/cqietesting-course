# -*- coding: utf-8 -*-
"""UI 自动化测试 - 业务管理 / 患者管理（对应接口 A2-01 / A2-03）

覆盖用例：
  UI-PAT-01 患者列表加载（表头、总条数、每页行数）
  UI-PAT-02 患者列表翻页
  UI-PAT-03 按患者姓名搜索（CSV 参数化，3 组关键字）
  UI-PAT-04 重置查询条件
  UI-PAT-05 患者详情弹窗（姓名、手机号等关键字段断言）
运行：python test_ui_patient_manage.py
"""
import unittest

import config as C
from base_page import UIBase, read_csv, log

ROUTE = '#/mamagement/patient'
SEARCH_PLACEHOLDER = '请输入病患姓名'
ALL_TOTAL = 24


class TestPatientManage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        C.ensure_dirs()
        cls.ui = UIBase()
        cls.ui.login()

    @classmethod
    def tearDownClass(cls):
        cls.ui.quit()

    # UI-PAT-01
    def test_01_患者列表加载(self):
        ui = self.ui
        with ui.case('UI-PAT-01 患者管理-列表加载'):
            ui.open_module(ROUTE, SEARCH_PLACEHOLDER)
            headers = ui.headers()
            log.info('  表头：%s', headers)
            for h in ('头像', '姓名', '护士姓名', '手机号', '就医医院', '性别', '家庭住址', '操作'):
                self.assertIn(h, headers, '缺少表头：%s' % h)
            self.assertEqual(ALL_TOTAL, ui.total_count(), '分页总条数与库中 24 条不一致')
            self.assertEqual(10, ui.row_count(), '默认每页应显示 10 行')
            ui.shot('患者管理-UI-PAT-01-列表加载')

    # UI-PAT-02
    def test_02_患者列表翻页(self):
        ui = self.ui
        with ui.case('UI-PAT-02 患者管理-列表翻页'):
            ui.open_module(ROUTE, SEARCH_PLACEHOLDER)
            first = ui.row_texts()
            self.assertTrue(ui.click_pager(2), '点击页码 2 后数据未刷新')
            second = ui.row_texts()
            self.assertEqual(2, ui.current_page(), '当前页码不是 2')
            self.assertEqual(10, ui.row_count(), '第 2 页应有 10 行')
            self.assertNotEqual(first, second, '翻页后数据未变化')
            log.info('  第2页首行：%s', second[0])
            ui.shot('患者管理-UI-PAT-02-第二页')

    # UI-PAT-03
    def test_03_按姓名搜索(self):
        ui = self.ui
        for row in read_csv('patient_search_cases.csv'):
            kw, expect = row['patientName'], int(row['expect_total'])
            with ui.case('UI-PAT-03 患者搜索-%s（期望共 %d 条）' % (kw, expect)):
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
                ui.shot('患者管理-UI-PAT-03-搜索-%s' % kw)

    # UI-PAT-04
    def test_04_重置查询条件(self):
        ui = self.ui
        with ui.case('UI-PAT-04 患者管理-重置条件'):
            ui.open_module(ROUTE, SEARCH_PLACEHOLDER)
            ui.search(SEARCH_PLACEHOLDER, '患者')
            self.assertEqual(ALL_TOTAL, ui.total_count())
            ui.reset()
            self.assertEqual(ALL_TOTAL, ui.total_count(), '重置后未回到全量 24 条')
            val = ui.driver.find_element(
                'xpath', "//input[@placeholder='%s']" % SEARCH_PLACEHOLDER).get_attribute('value')
            self.assertIn(val, ('', None), '重置后搜索框未清空，实际：%s' % val)
            ui.shot('患者管理-UI-PAT-04-重置条件')

    # UI-PAT-05
    def test_05_患者详情弹窗(self):
        ui = self.ui
        with ui.case('UI-PAT-05 患者管理-详情弹窗'):
            ui.open_module(ROUTE, SEARCH_PLACEHOLDER)
            ui.search(SEARCH_PLACEHOLDER, '患者01')
            wrap = ui.open_detail(0)
            title = ui.dialog_title(wrap)
            body = wrap.text
            log.info('  弹窗标题：%s', title)
            self.assertEqual('查看患者信息', title, '详情弹窗标题不符')
            self.assertIn('患者01', body, '弹窗未显示患者姓名')
            self.assertIn('19900000001', body, '弹窗未显示患者手机号')
            self.assertIn('重庆医科大学附属第一医院', body, '弹窗未显示就医医院')
            ui.shot('患者管理-UI-PAT-05-详情弹窗')
            ui.close_dialog()


if __name__ == '__main__':
    unittest.main(verbosity=2)
