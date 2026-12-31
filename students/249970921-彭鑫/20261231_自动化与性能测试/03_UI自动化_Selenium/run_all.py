# -*- coding: utf-8 -*-
"""UI 自动化批量执行入口

用法： python run_all.py
输出： 控制台日志 + 结果/运行日志.txt + 结果/执行汇总.txt + 结果/截图/*.png
"""
import os
import sys
import time
import logging
import unittest

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE_DIR)
sys.path.insert(0, BASE_DIR)

import config as C  # noqa: E402

C.ensure_dirs()
LOG_FILE = os.path.join(C.RESULT_DIR, '运行日志.txt')
SUMMARY_FILE = os.path.join(C.RESULT_DIR, '执行汇总.txt')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(LOG_FILE, mode='w', encoding='utf-8'),
    ])
log = logging.getLogger('ui')


def main():
    log.info('=' * 70)
    log.info('UI 自动化测试开始｜学号 249970921 彭鑫｜被测环境 %s', C.BASE_URL)
    log.info('模块：系统管理/用户管理、业务管理/患者管理、消息管理/护理知识')
    log.info('=' * 70)
    suite = unittest.TestLoader().discover(BASE_DIR, pattern='test_ui_*.py')
    missing = suite.countTestCases()
    if missing == 0:
        log.error('未发现测试用例，请检查 test_ui_*.py 是否在同一目录')
        return 2
    log.info('共加载 %d 个测试方法', missing)
    t0 = time.time()
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    cost = time.time() - t0
    passed = result.testsRun - len(result.failures) - len(result.errors)
    lines = [
        'UI 自动化测试执行汇总',
        '执行时间：%s' % time.strftime('%Y-%m-%d %H:%M:%S'),
        '被测环境：%s（Nginx 反向代理 -> 后端 8080）' % C.BASE_URL,
        '测试账号：%s' % C.TEST_PHONE,
        '用例方法数：%d，通过：%d，失败：%d，错误：%d，跳过：%d'
        % (result.testsRun, passed, len(result.failures), len(result.errors), len(result.skipped)),
        '总耗时：%.1f 秒' % cost,
        '截图目录：结果/截图（%d 张）' % len([f for f in os.listdir(C.SHOT_DIR) if f.endswith('.png')]),
        '',
        '结论：%s' % ('全部通过' if result.wasSuccessful() else '存在失败/错误，详见 运行日志.txt'),
    ]
    if result.failures or result.errors:
        lines.append('')
        lines.append('失败明细：')
        for case, tb in list(result.failures) + list(result.errors):
            lines.append('  - %s' % case)
            lines.append('    ' + tb.strip().splitlines()[-1])
    text = '\n'.join(lines)
    with open(SUMMARY_FILE, 'w', encoding='utf-8') as f:
        f.write(text + '\n')
    log.info('=' * 70)
    log.info('\n' + text)
    log.info('=' * 70)
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    sys.exit(main())
