"""
GhostNav - 报告生成器单元测试
"""

import unittest
import sys
import os
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ghostnav.core.collector import FingerprintCollector
from ghostnav.core.detector import PrivacyDetector
from ghostnav.core.scorer import FingerprintScorer
from ghostnav.core.reporter import ReportGenerator


class TestReportGenerator(unittest.TestCase):
    """ReportGenerator 测试类。"""

    def _create_full_data(self, browser="chrome", os_type="windows", seed=42):
        """辅助方法：创建完整的测试数据。"""
        config = {"browser": browser, "os_type": os_type}
        collector = FingerprintCollector(config=config, seed=seed)
        fingerprint = collector.collect_all()

        detector = PrivacyDetector(fingerprint)
        detection = detector.detect_all()

        scorer = FingerprintScorer(fingerprint)
        scoring = scorer.score()

        return fingerprint, detection, scoring

    def test_init_fingerprint_only(self):
        """测试仅指纹初始化。"""
        fp, _, _ = self._create_full_data()
        reporter = ReportGenerator(fp)
        self.assertEqual(reporter.fingerprint, fp)
        self.assertIsNone(reporter.detection)
        self.assertIsNone(reporter.scoring)

    def test_init_with_detection(self):
        """测试带检测结果初始化。"""
        fp, detection, _ = self._create_full_data()
        reporter = ReportGenerator(fp, detection=detection)
        self.assertIsNotNone(reporter.detection)

    def test_init_with_scoring(self):
        """测试带评分结果初始化。"""
        fp, _, scoring = self._create_full_data()
        reporter = ReportGenerator(fp, scoring=scoring)
        self.assertIsNotNone(reporter.scoring)

    def test_init_with_all(self):
        """测试完整数据初始化。"""
        fp, detection, scoring = self._create_full_data()
        reporter = ReportGenerator(fp, detection=detection, scoring=scoring)
        self.assertIsNotNone(reporter.fingerprint)
        self.assertIsNotNone(reporter.detection)
        self.assertIsNotNone(reporter.scoring)

    def test_generate_terminal(self):
        """测试终端格式报告生成。"""
        fp, detection, scoring = self._create_full_data()
        reporter = ReportGenerator(fp, detection=detection, scoring=scoring)
        output = reporter.generate("terminal")

        self.assertIsInstance(output, str)
        self.assertGreater(len(output), 0)
        self.assertIn("GhostNav", output)
        self.assertIn("Fingerprint", output)

    def test_generate_json(self):
        """测试 JSON 格式报告生成。"""
        fp, detection, scoring = self._create_full_data()
        reporter = ReportGenerator(fp, detection=detection, scoring=scoring)
        output = reporter.generate("json")

        self.assertIsInstance(output, str)
        # 验证是有效的 JSON
        parsed = json.loads(output)
        self.assertIn("report_version", parsed)
        self.assertIn("fingerprint", parsed)
        self.assertIn("privacy_detection", parsed)
        self.assertIn("scoring", parsed)

    def test_generate_markdown(self):
        """测试 Markdown 格式报告生成。"""
        fp, detection, scoring = self._create_full_data()
        reporter = ReportGenerator(fp, detection=detection, scoring=scoring)
        output = reporter.generate("markdown")

        self.assertIsInstance(output, str)
        self.assertGreater(len(output), 0)
        self.assertIn("# GhostNav", output)
        self.assertIn("## Fingerprint", output)

    def test_generate_html(self):
        """测试 HTML 格式报告生成。"""
        fp, detection, scoring = self._create_full_data()
        reporter = ReportGenerator(fp, detection=detection, scoring=scoring)
        output = reporter.generate("html")

        self.assertIsInstance(output, str)
        self.assertGreater(len(output), 0)
        self.assertIn("<!DOCTYPE html>", output)
        self.assertIn("<html", output)
        self.assertIn("</html>", output)
        self.assertIn("GhostNav", output)
        self.assertIn("Fingerprint", output)
        self.assertIn("<style>", output)

    def test_generate_html_has_inline_css(self):
        """测试 HTML 报告包含内联 CSS。"""
        fp, detection, scoring = self._create_full_data()
        reporter = ReportGenerator(fp, detection=detection, scoring=scoring)
        output = reporter.generate("html")

        # 验证包含关键 CSS 样式
        self.assertIn("background-color", output)
        self.assertIn("border-radius", output)
        self.assertIn("font-family", output)
        self.assertIn("padding", output)

    def test_generate_html_has_tables(self):
        """测试 HTML 报告包含数据表格。"""
        fp, detection, scoring = self._create_full_data()
        reporter = ReportGenerator(fp, detection=detection, scoring=scoring)
        output = reporter.generate("html")

        self.assertIn("<table", output)
        self.assertIn("<thead", output)
        self.assertIn("<tbody", output)
        self.assertIn("<tr", output)
        self.assertIn("<th", output)
        self.assertIn("<td", output)

    def test_generate_html_has_score_section(self):
        """测试 HTML 报告包含评分部分。"""
        fp, detection, scoring = self._create_full_data()
        reporter = ReportGenerator(fp, detection=detection, scoring=scoring)
        output = reporter.generate("html")

        self.assertIn("Uniqueness Score", output)
        self.assertIn("score-circle", output)
        self.assertIn("Dimension Breakdown", output)

    def test_generate_html_has_detection_section(self):
        """测试 HTML 报告包含隐私检测部分。"""
        fp, detection, scoring = self._create_full_data()
        reporter = ReportGenerator(fp, detection=detection, scoring=scoring)
        output = reporter.generate("html")

        self.assertIn("Privacy Detection", output)
        self.assertIn("Overall Risk", output)
        self.assertIn("Detection Results", output)

    def test_generate_invalid_format(self):
        """测试无效的输出格式。"""
        fp, _, _ = self._create_full_data()
        reporter = ReportGenerator(fp)

        with self.assertRaises(ValueError):
            reporter.generate("xml")

    def test_generate_json_fingerprint_only(self):
        """测试仅指纹的 JSON 报告。"""
        fp, _, _ = self._create_full_data()
        reporter = ReportGenerator(fp)
        output = reporter.generate("json")

        parsed = json.loads(output)
        self.assertIn("fingerprint", parsed)
        self.assertNotIn("privacy_detection", parsed)
        self.assertNotIn("scoring", parsed)

    def test_generate_terminal_fingerprint_only(self):
        """测试仅指纹的终端报告。"""
        fp, _, _ = self._create_full_data()
        reporter = ReportGenerator(fp)
        output = reporter.generate("terminal")

        self.assertIn("User-Agent", output)
        self.assertIn("Browser", output)

    def test_json_report_structure(self):
        """测试 JSON 报告结构。"""
        fp, detection, scoring = self._create_full_data()
        reporter = ReportGenerator(fp, detection=detection, scoring=scoring)
        output = reporter.generate("json")

        parsed = json.loads(output)
        self.assertEqual(parsed["report_version"], "1.0.0")
        self.assertIn("generated_at", parsed)
        self.assertIsInstance(parsed["fingerprint"], dict)

    def test_markdown_has_tables(self):
        """测试 Markdown 报告包含表格。"""
        fp, detection, scoring = self._create_full_data()
        reporter = ReportGenerator(fp, detection=detection, scoring=scoring)
        output = reporter.generate("markdown")

        self.assertIn("| Property | Value |", output)
        self.assertIn("|----------|-------|", output)

    def test_markdown_has_score(self):
        """测试 Markdown 报告包含评分。"""
        fp, detection, scoring = self._create_full_data()
        reporter = ReportGenerator(fp, detection=detection, scoring=scoring)
        output = reporter.generate("markdown")

        self.assertIn("## Uniqueness Score", output)
        self.assertIn(str(int(scoring["total_score"])), output)

    def test_markdown_has_detection(self):
        """测试 Markdown 报告包含检测。"""
        fp, detection, scoring = self._create_full_data()
        reporter = ReportGenerator(fp, detection=detection, scoring=scoring)
        output = reporter.generate("markdown")

        self.assertIn("## Privacy Detection", output)
        self.assertIn("### Detection Results", output)
        self.assertIn("### Remediation", output)

    def test_terminal_has_colored_output(self):
        """测试终端报告包含 ANSI 颜色码。"""
        from ghostnav.utils.formatters import set_color_enabled
        # 强制启用颜色以测试 ANSI 输出
        set_color_enabled(True)

        fp, detection, scoring = self._create_full_data()
        reporter = ReportGenerator(fp, detection=detection, scoring=scoring)
        output = reporter.generate("terminal")

        # 终端输出应包含 ANSI 转义码
        self.assertIn("\033[", output)

    def test_sanitize_fingerprint(self):
        """测试指纹数据清理。"""
        fp, _, _ = self._create_full_data()
        sanitized = ReportGenerator._sanitize_fingerprint(fp)

        self.assertIsInstance(sanitized, dict)
        for key, value in sanitized.items():
            self.assertIsInstance(value, (str, int, float, bool, type(None), list, dict))

    def test_html_report_responsive(self):
        """测试 HTML 报告包含响应式设计。"""
        fp, detection, scoring = self._create_full_data()
        reporter = ReportGenerator(fp, detection=detection, scoring=scoring)
        output = reporter.generate("html")

        self.assertIn("@media", output)
        self.assertIn("max-width", output)


if __name__ == "__main__":
    unittest.main()
