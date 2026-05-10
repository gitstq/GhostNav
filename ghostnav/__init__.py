"""
GhostNav - 轻量级浏览器指纹伪装与隐私导航CLI引擎

一个纯 Python 标准库实现的浏览器指纹分析工具，
支持指纹采集、生成、隐私检测、唯一性评分和多格式报告导出。
"""

__version__ = "1.0.0"
__author__ = "GhostNav Team"
__license__ = "MIT"

from ghostnav.core.collector import FingerprintCollector
from ghostnav.core.generator import FingerprintGenerator
from ghostnav.core.detector import PrivacyDetector
from ghostnav.core.scorer import FingerprintScorer
from ghostnav.core.reporter import ReportGenerator

__all__ = [
    "FingerprintCollector",
    "FingerprintGenerator",
    "PrivacyDetector",
    "FingerprintScorer",
    "ReportGenerator",
]
