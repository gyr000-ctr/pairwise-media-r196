import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lootpitylock import LootPityLock


def pytest_runtest_setup(item):
    """每个测试开始前清空共享奖池，保证测试之间状态隔离。"""
    LootPityLock.reset_pool()
