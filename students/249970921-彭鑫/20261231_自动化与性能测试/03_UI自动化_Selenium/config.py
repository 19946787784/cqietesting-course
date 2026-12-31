# -*- coding: utf-8 -*-
"""UI 自动化测试 - 环境与参数配置（学号 249970921 彭鑫）"""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')
RESULT_DIR = os.path.join(BASE_DIR, '结果')
SHOT_DIR = os.path.join(RESULT_DIR, '截图')

# 被测前端（Nginx 反向代理 8091 -> 后端 8080）
BASE_URL = 'http://localhost:8091'
# 浏览器驱动
CHROMEDRIVER = 'C:/chromedriver/chromedriver.exe'
# 测试账号：管理员
TEST_PHONE = '15088889999'
TEST_PASSWORD = '123456'

# 显式等待超时（秒）与页面渲染缓冲（秒）
EXPLICIT_WAIT = 15
PAGE_SETTLE = 2.5


def ensure_dirs():
    for d in (DATA_DIR, RESULT_DIR, SHOT_DIR):
        os.makedirs(d, exist_ok=True)
