# -*- coding: utf-8 -*-
"""UI 自动化公共基类：驱动管理、登录、元素定位、显式等待、截图、表格读取

设计要点：
1) 登录用 JS 赋值 + 派发 input 事件，规避 ElementUI 输入框 send_keys 重复输入的问题；
2) 所有元素定位使用「显式等待 + 语义化定位」（placeholder / 文本），不依赖脆弱的绝对 XPath；
3) 表格、分页、搜索、详情弹窗封装为可复用方法，3 个模块共用，减少重复代码。
"""
import os
import re
import time
import csv
import logging
from contextlib import contextmanager

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import config as C

log = logging.getLogger('ui')


def read_csv(name):
    """读取参数化数据文件（UTF-8），返回 list[dict]"""
    path = os.path.join(C.DATA_DIR, name)
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


class UIBase(object):
    """页面对象基类"""

    def __init__(self):
        C.ensure_dirs()
        opts = webdriver.ChromeOptions()
        opts.add_argument('--start-maximized')
        opts.add_argument('--disable-gpu')
        opts.add_argument('--lang=zh-CN')
        opts.add_experimental_option('excludeSwitches', ['enable-logging'])
        self.driver = webdriver.Chrome(service=Service(C.CHROMEDRIVER), options=opts)
        self.wait = WebDriverWait(self.driver, C.EXPLICIT_WAIT)

    # ---------- 基础设施 ----------

    def quit(self):
        try:
            self.driver.quit()
        except Exception:
            pass

    def shot(self, name):
        """全屏截图，保存到 结果/截图"""
        path = os.path.join(C.SHOT_DIR, name + '.png')
        self.driver.save_screenshot(path)
        log.info('  截图 -> %s', os.path.basename(path))
        return path

    def js_input(self, el, text):
        """JS 赋值并派发 input/change 事件（ElementUI 表单必须这样才生效）"""
        self.driver.execute_script(
            "arguments[0].value=arguments[1];"
            "arguments[0].dispatchEvent(new Event('input',{bubbles:true}));"
            "arguments[0].dispatchEvent(new Event('change',{bubbles:true}));", el, text)

    def poll(self, fn, timeout=None, interval=0.3):
        """轮询直到 fn 返回真值，返回该值；超时返回最后一次结果"""
        timeout = timeout or C.EXPLICIT_WAIT
        end = time.time() + timeout
        val = None
        while time.time() < end:
            val = fn()
            if val:
                return val
            time.sleep(interval)
        return val

    @contextmanager
    def case(self, name):
        """用例上下文：统一记录开始/通过/失败日志，失败自动截图"""
        log.info('---- 用例开始：%s', name)
        t0 = time.time()
        try:
            yield
            log.info('---- 用例通过：%s（耗时 %.1fs）', name, time.time() - t0)
        except Exception:
            log.error('---- 用例失败：%s（耗时 %.1fs）', name, time.time() - t0)
            self.shot('失败-' + re.sub(r'[^\w\u4e00-\u9fa5-]', '_', name))
            raise

    # ---------- 登录 ----------

    def login(self, phone=C.TEST_PHONE, password=C.TEST_PASSWORD):
        d = self.driver
        d.get(C.BASE_URL + '/#/login')
        box = self.wait.until(EC.presence_of_element_located(
            (By.XPATH, "//input[@placeholder='请输入手机号']")))
        self.js_input(box, phone)
        self.js_input(d.find_element(By.XPATH, "//input[@type='password']"), password)
        time.sleep(0.3)
        d.find_element(By.XPATH, "//button[contains(.,'登录')]").click()
        self.wait.until(lambda x: '#/dashboard' in x.current_url)
        log.info('登录成功：%s，当前地址 %s', phone, d.current_url)
        return self

    # ---------- 菜单与路由 ----------

    def open_module(self, route, keyword_placeholder):
        """通过 hash 路由进入模块，并等待搜索框出现（说明页面渲染完成）"""
        self.driver.get(C.BASE_URL + '/' + route)
        self.wait.until(EC.presence_of_element_located(
            (By.XPATH, "//input[@placeholder='%s']" % keyword_placeholder)))
        self.wait.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, '.el-table__header')))
        time.sleep(C.PAGE_SETTLE)
        log.info('进入模块 %s（%s）', route, self.breadcrumb())
        return self

    def breadcrumb(self):
        return ''.join(x.text for x in self.driver.find_elements(
            By.CSS_SELECTOR, '.el-breadcrumb__item'))

    # ---------- 表格 ----------

    def headers(self):
        return [th.text.strip() for th in self.driver.find_elements(
            By.CSS_SELECTOR, '.el-table__header th') if th.text.strip()]

    def rows(self):
        return self.driver.find_elements(By.CSS_SELECTOR, '.el-table__body-wrapper tbody tr')

    def row_texts(self):
        return [r.text.replace('\n', '|') for r in self.rows()]

    def row_count(self):
        return len(self.rows())

    def cell(self, row_index, col_index):
        """读取第 row_index 行第 col_index 列的单元格文本（列下标从 0 开始）"""
        tds = self.rows()[row_index].find_elements(By.TAG_NAME, 'td')
        return tds[col_index].text.strip() if len(tds) > col_index else ''

    def total_count(self):
        """解析分页组件中的「共 N 条」；无数据时分页被隐藏，按 0 条处理"""
        txt = ''.join(p.text for p in self.driver.find_elements(By.CSS_SELECTOR, '.el-pagination'))
        m = re.search(r'共\s*(\d+)\s*条', txt)
        if m:
            return int(m.group(1))
        return 0 if self.row_count() == 0 else -1

    def empty_text(self):
        els = self.driver.find_elements(By.CSS_SELECTOR, '.el-table__empty-text')
        return els[0].text.strip() if els else ''

    # ---------- 操作 ----------

    def button(self, text):
        """按按钮可见文本定位按钮"""
        return self.driver.find_element(By.XPATH, "//button[.//span[normalize-space(text())='%s']]" % text)

    def click_button(self, text):
        btn = self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//button[.//span[normalize-space(text())='%s']]" % text)))
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'})", btn)
        btn.click()
        log.info('  点击按钮【%s】', text)

    def search(self, placeholder, keyword):
        """在搜索框中输入关键字并点击搜索，等待表格刷新"""
        inp = self.wait.until(EC.presence_of_element_located(
            (By.XPATH, "//input[@placeholder='%s']" % placeholder)))
        self.js_input(inp, keyword)
        time.sleep(0.3)
        self.click_button('搜索')
        time.sleep(C.PAGE_SETTLE)
        log.info('  搜索 %s=%s -> 共 %s 条 / %s 行', placeholder, keyword,
                 self.total_count(), self.row_count())

    def reset(self):
        self.click_button('重置')
        time.sleep(C.PAGE_SETTLE)
        log.info('  重置条件 -> 共 %s 条', self.total_count())

    def current_page(self):
        els = self.driver.find_elements(By.CSS_SELECTOR, '.el-pager li.active')
        return int(els[0].text) if els else -1

    def click_pager(self, page):
        """点击分页页码，并等待表格数据刷新"""
        old = self.row_texts()
        li = self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//div[contains(@class,'el-pagination')]//li[@class='number' and normalize-space(text())='%d']" % page)))
        li.click()
        log.info('  点击页码 %s', page)
        changed = self.poll(lambda: self.row_texts() != old and self.current_page() == page)
        time.sleep(0.8)
        return bool(changed)

    def open_detail(self, index=0):
        """点击第 index 行的【详情】，返回可见弹窗元素与文本"""
        btns = self.driver.find_elements(
            By.XPATH, "//button[.//span[normalize-space(text())='详情']]")
        if index >= len(btns):
            raise AssertionError('详情按钮不足 %d 个，实际 %d 个' % (index + 1, len(btns)))
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'})", btns[index])
        btns[index].click()
        log.info('  点击第 %d 行【详情】', index + 1)
        wrap = self.poll(lambda: self.visible_dialog())
        if not wrap:
            raise AssertionError('未出现详情弹窗')
        time.sleep(0.8)
        return wrap

    def visible_dialog(self):
        for wrap in self.driver.find_elements(By.CSS_SELECTOR, '.el-dialog__wrapper'):
            if wrap.value_of_css_property('display') != 'none':
                return wrap
        return None

    def close_dialog(self):
        wrap = self.visible_dialog()
        if wrap:
            btns = wrap.find_elements(By.XPATH, ".//button[.//span[normalize-space(text())='关 闭' or normalize-space(text())='关闭' or normalize-space(text())='取 消']]")
            if btns:
                btns[0].click()
            else:
                self.driver.execute_script("arguments[0].click()", wrap.find_elements(
                    By.CSS_SELECTOR, '.el-dialog__headerbtn')[0])
            self.poll(lambda: self.visible_dialog() is None)
            log.info('  关闭弹窗')

    def dialog_title(self, wrap):
        els = wrap.find_elements(By.CSS_SELECTOR, '.el-dialog__title')
        if els and els[0].text.strip():
            return els[0].text.strip()
        return wrap.text.split('\n')[0].strip()
