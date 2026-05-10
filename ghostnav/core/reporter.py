"""
GhostNav - 报告生成器

支持多格式导出指纹分析报告，包括 JSON、Markdown、HTML 和终端彩色输出。
报告包含指纹概览、各维度详情、风险检测、评分和建议。
"""

import json
import time
from datetime import datetime

from ghostnav.utils.formatters import (
    Colors, style, bold, dim, red, green, yellow, blue,
    magenta, cyan, bright_red, bright_green, bright_yellow,
    bright_cyan, gray, bold_red, bold_green, bold_yellow,
    bold_blue, bold_cyan, underline, risk_badge, render_table,
    section_header, sub_header, key_value, info, success,
    warning, error, score_meter, strip_ansi,
)


class ReportGenerator:
    """指纹分析报告生成器。

    支持多种输出格式：
    - terminal: 终端彩色输出
    - json: JSON 格式
    - markdown: Markdown 格式
    - html: HTML 格式（带内联 CSS）

    Attributes:
        fingerprint: 指纹数据。
        detection: 隐私检测结果。
        scoring: 评分结果。
    """

    def __init__(self, fingerprint, detection=None, scoring=None):
        """初始化报告生成器。

        Args:
            fingerprint: 浏览器指纹数据字典。
            detection: 隐私检测结果字典（可选）。
            scoring: 评分结果字典（可选）。
        """
        self.fingerprint = fingerprint
        self.detection = detection
        self.scoring = scoring

    def generate(self, format_type="terminal"):
        """生成报告。

        Args:
            format_type: 输出格式 (terminal/json/markdown/html)。

        Returns:
            格式化后的报告字符串。

        Raises:
            ValueError: 如果格式类型不支持。
        """
        generators = {
            "terminal": self._generate_terminal,
            "json": self._generate_json,
            "markdown": self._generate_markdown,
            "html": self._generate_html,
        }

        generator = generators.get(format_type)
        if not generator:
            raise ValueError(
                f"不支持的格式: {format_type}。"
                f"支持的格式: {', '.join(generators.keys())}"
            )

        return generator()

    def _generate_terminal(self):
        """生成终端彩色报告。

        Returns:
            终端格式的报告字符串。
        """
        lines = []

        # 横幅
        lines.append(bold_cyan("  ╔══════════════════════════════════════════════╗"))
        lines.append(bold_cyan("  ║") + bold("       GhostNav Fingerprint Report       ") + bold_cyan("║"))
        lines.append(bold_cyan("  ║") + dim(f"       Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}       ") + bold_cyan("║"))
        lines.append(bold_cyan("  ╚══════════════════════════════════════════════╝"))
        lines.append("")

        # 指纹概览
        lines.append(section_header("  Fingerprint Overview"))
        lines.append(key_value("User-Agent", dim(self.fingerprint.get("user_agent", "N/A")[:70])))
        lines.append(key_value("Browser", bold(self.fingerprint.get("browser_family", "N/A"))))
        lines.append(key_value("OS", bold(self.fingerprint.get("os_type", "N/A"))))
        lines.append(key_value("Platform", self.fingerprint.get("platform", "N/A")))
        lines.append(key_value("Screen", self.fingerprint.get("screen_resolution", "N/A")))
        lines.append(key_value("Timezone", self.fingerprint.get("timezone", "N/A")))
        lines.append(key_value("Language", self.fingerprint.get("language", "N/A")))
        lines.append(key_value("Canvas Hash", dim(self.fingerprint.get("canvas_hash", "N/A"))))
        lines.append(key_value("WebGL Renderer", dim(self.fingerprint.get("webgl_renderer", "N/A")[:60])))
        lines.append(key_value("Fonts", str(self.fingerprint.get("font_count", 0)) + " detected"))
        lines.append(key_value("Audio Hash", dim(self.fingerprint.get("audio_hash", "N/A"))))
        lines.append(key_value("CPU Cores", str(self.fingerprint.get("hardware_concurrency", "N/A"))))
        lines.append(key_value("Device Memory", str(self.fingerprint.get("device_memory", "N/A")) + " GB"))
        lines.append(key_value("Touch Support", str(self.fingerprint.get("touch_support", "N/A"))))
        lines.append(key_value("DNT", str(self.fingerprint.get("dnt", "N/A"))))
        lines.append(key_value("Plugins", str(self.fingerprint.get("plugin_count", 0))))

        # 评分部分
        if self.scoring:
            lines.append(section_header("  Uniqueness Score"))
            score = self.scoring["total_score"]
            risk = self.scoring["risk_level"]
            lines.append(score_meter(score))
            lines.append("")

            # 维度分数表格
            headers = ["Dimension", "Score", "Max", "Percentage"]
            rows = []
            for dim_name, dim_data in self.scoring["dimension_scores"].items():
                label = dim_data["label"]
                s = dim_data["score"]
                m = dim_data["max_score"]
                pct = f"{s / m * 100:.0f}%" if m > 0 else "N/A"

                # 根据百分比着色
                ratio = s / m if m > 0 else 0
                if ratio > 0.6:
                    pct_colored = bright_red(pct)
                elif ratio > 0.3:
                    pct_colored = bright_yellow(pct)
                else:
                    pct_colored = green(pct)

                rows.append([label, str(s), str(m), pct_colored])

            lines.append(render_table(headers, rows))

            # 建议
            if self.scoring.get("suggestions"):
                lines.append(sub_header("  Suggestions"))
                for i, sug in enumerate(self.scoring["suggestions"], 1):
                    priority = sug.get("priority", "low")
                    if priority == "high":
                        icon = bright_red("!")
                    elif priority == "medium":
                        icon = bright_yellow("!")
                    else:
                        icon = blue("i")
                    lines.append(f"  {icon} {sug['message']}")

        # 隐私检测部分
        if self.detection:
            lines.append(section_header("  Privacy Detection"))
            overall = self.detection["overall_risk"]
            lines.append(f"  Overall Risk: {risk_badge(overall)}")
            lines.append(f"  Total Checks: {self.detection['total_checks']}")
            lines.append(f"  High/Critical: {bright_red(str(self.detection.get('high_risk_count', 0)))}")
            lines.append(f"  Medium: {bright_yellow(str(self.detection.get('medium_risk_count', 0)))}")
            lines.append(f"  Low: {green(str(self.detection.get('low_risk_count', 0)))}")
            lines.append("")

            headers = ["Check", "Risk", "Description"]
            rows = []
            for result in self.detection["results"]:
                name = result["check_name"]
                risk = risk_badge(result["risk_level"])
                desc = result["description"][:50] + "..." if len(result["description"]) > 50 else result["description"]
                rows.append([name, risk, desc])

            lines.append(render_table(headers, rows))

            # 详细建议
            lines.append(sub_header("  Remediation"))
            for result in self.detection["results"]:
                if result["risk_level"] in ("high", "critical", "medium"):
                    lines.append(f"  {bold(result['check_name'])}:")
                    lines.append(f"    {dim(result['suggestion'])}")

        lines.append("")
        lines.append(dim("  ─" * 30))
        lines.append(dim("  Report generated by GhostNav v1.0.0"))
        lines.append("")

        return "\n".join(lines)

    def _generate_json(self):
        """生成 JSON 格式报告。

        Returns:
            JSON 格式的报告字符串。
        """
        report = {
            "report_version": "1.0.0",
            "generated_at": datetime.now().isoformat(),
            "fingerprint": self._sanitize_fingerprint(self.fingerprint),
        }

        if self.detection:
            report["privacy_detection"] = self.detection

        if self.scoring:
            report["scoring"] = self.scoring

        return json.dumps(report, indent=2, ensure_ascii=False, default=str)

    def _generate_markdown(self):
        """生成 Markdown 格式报告。

        Returns:
            Markdown 格式的报告字符串。
        """
        lines = []
        lines.append("# GhostNav Fingerprint Report")
        lines.append("")
        lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"**Browser:** {self.fingerprint.get('browser_family', 'N/A')}")
        lines.append(f"**OS:** {self.fingerprint.get('os_type', 'N/A')}")
        lines.append("")

        # 指纹概览
        lines.append("## Fingerprint Overview")
        lines.append("")
        lines.append("| Property | Value |")
        lines.append("|----------|-------|")

        overview_items = [
            ("User-Agent", self.fingerprint.get("user_agent", "N/A")),
            ("Platform", self.fingerprint.get("platform", "N/A")),
            ("Screen Resolution", self.fingerprint.get("screen_resolution", "N/A")),
            ("Color Depth", str(self.fingerprint.get("color_depth", "N/A"))),
            ("Pixel Ratio", str(self.fingerprint.get("pixel_ratio", "N/A"))),
            ("Timezone", self.fingerprint.get("timezone", "N/A")),
            ("Language", self.fingerprint.get("language", "N/A")),
            ("Canvas Hash", self.fingerprint.get("canvas_hash", "N/A")),
            ("WebGL Vendor", self.fingerprint.get("webgl_vendor", "N/A")),
            ("WebGL Renderer", self.fingerprint.get("webgl_renderer", "N/A")),
            ("Font Count", str(self.fingerprint.get("font_count", 0))),
            ("Audio Hash", self.fingerprint.get("audio_hash", "N/A")),
            ("CPU Cores", str(self.fingerprint.get("hardware_concurrency", "N/A"))),
            ("Device Memory", str(self.fingerprint.get("device_memory", "N/A")) + " GB"),
            ("Touch Support", str(self.fingerprint.get("touch_support", "N/A"))),
            ("DNT", str(self.fingerprint.get("dnt", "N/A"))),
            ("Plugin Count", str(self.fingerprint.get("plugin_count", 0))),
        ]

        for prop, val in overview_items:
            # 截断过长的值
            val_display = str(val)[:80] + "..." if len(str(val)) > 80 else str(val)
            lines.append(f"| {prop} | `{val_display}` |")

        lines.append("")

        # 评分
        if self.scoring:
            lines.append("## Uniqueness Score")
            lines.append("")
            score = self.scoring["total_score"]
            risk = self.scoring["risk_level"]
            risk_emoji = {"low": "🟢", "medium": "🟡", "high": "🟠", "critical": "🔴"}
            lines.append(f"**Score:** {score}/100 {risk_emoji.get(risk, '')} `{risk.upper()}`")
            lines.append("")

            lines.append("### Dimension Scores")
            lines.append("")
            lines.append("| Dimension | Score | Max | Percentage |")
            lines.append("|-----------|-------|-----|------------|")

            for dim_name, dim_data in self.scoring["dimension_scores"].items():
                label = dim_data["label"]
                s = dim_data["score"]
                m = dim_data["max_score"]
                pct = f"{s / m * 100:.0f}%" if m > 0 else "N/A"
                lines.append(f"| {label} | {s} | {m} | {pct} |")

            lines.append("")

            if self.scoring.get("suggestions"):
                lines.append("### Suggestions")
                lines.append("")
                for sug in self.scoring["suggestions"]:
                    priority = sug.get("priority", "low")
                    lines.append(f"- **[{priority.upper()}]** {sug['message']}")
                lines.append("")

        # 隐私检测
        if self.detection:
            lines.append("## Privacy Detection")
            lines.append("")
            overall = self.detection["overall_risk"]
            lines.append(f"**Overall Risk:** `{overall.upper()}`")
            lines.append("")

            lines.append("### Detection Results")
            lines.append("")
            lines.append("| Check | Risk Level | Description |")
            lines.append("|-------|-----------|-------------|")

            for result in self.detection["results"]:
                name = result["check_name"]
                risk = result["risk_level"].upper()
                desc = result["description"][:80] + "..." if len(result["description"]) > 80 else result["description"]
                lines.append(f"| {name} | `{risk}` | {desc} |")

            lines.append("")

            lines.append("### Remediation")
            lines.append("")
            for result in self.detection["results"]:
                if result["risk_level"] in ("high", "critical", "medium"):
                    lines.append(f"**{result['check_name']}:**")
                    lines.append(f"> {result['suggestion']}")
                    lines.append("")

        lines.append("---")
        lines.append("")
        lines.append("*Report generated by GhostNav v1.0.0*")

        return "\n".join(lines)

    def _generate_html(self):
        """生成 HTML 格式报告（带内联 CSS）。

        Returns:
            HTML 格式的报告字符串。
        """
        fp = self.fingerprint

        # 构建指纹概览表格行
        overview_rows = ""
        overview_items = [
            ("User-Agent", fp.get("user_agent", "N/A")),
            ("Platform", fp.get("platform", "N/A")),
            ("Screen Resolution", fp.get("screen_resolution", "N/A")),
            ("Color Depth", str(fp.get("color_depth", "N/A"))),
            ("Pixel Ratio", str(fp.get("pixel_ratio", "N/A"))),
            ("Timezone", fp.get("timezone", "N/A")),
            ("Language", fp.get("language", "N/A")),
            ("Canvas Hash", fp.get("canvas_hash", "N/A")),
            ("WebGL Vendor", fp.get("webgl_vendor", "N/A")),
            ("WebGL Renderer", fp.get("webgl_renderer", "N/A")),
            ("Font Count", str(fp.get("font_count", 0))),
            ("Audio Hash", fp.get("audio_hash", "N/A")),
            ("CPU Cores", str(fp.get("hardware_concurrency", "N/A"))),
            ("Device Memory", str(fp.get("device_memory", "N/A")) + " GB"),
            ("Touch Support", str(fp.get("touch_support", "N/A"))),
            ("DNT", str(fp.get("dnt", "N/A"))),
            ("Plugin Count", str(fp.get("plugin_count", 0))),
        ]

        for i, (prop, val) in enumerate(overview_items):
            bg = "#f8f9fa" if i % 2 == 0 else "#ffffff"
            val_display = str(val)[:100]
            overview_rows += f"""
            <tr style="background-color: {bg};">
                <td style="padding: 10px 15px; font-weight: 600; color: #2c3e50; border-bottom: 1px solid #e9ecef;">{prop}</td>
                <td style="padding: 10px 15px; color: #495057; border-bottom: 1px solid #e9ecef; font-family: 'Courier New', monospace; font-size: 13px;">{val_display}</td>
            </tr>"""

        # 评分部分
        score_section = ""
        if self.scoring:
            score = self.scoring["total_score"]
            risk = self.scoring["risk_level"]

            risk_colors = {
                "low": "#27ae60",
                "medium": "#f39c12",
                "high": "#e67e22",
                "critical": "#e74c3c",
            }
            risk_color = risk_colors.get(risk, "#95a5a6")

            # 评分条
            score_section = f"""
            <div class="section">
                <h2>Uniqueness Score</h2>
                <div class="score-container">
                    <div class="score-circle" style="border-color: {risk_color};">
                        <span class="score-number" style="color: {risk_color};">{score:.0f}</span>
                        <span class="score-label">/100</span>
                    </div>
                    <div class="score-info">
                        <span class="risk-badge" style="background-color: {risk_color};">{risk.upper()}</span>
                        <p>The higher the score, the easier it is to track this browser.</p>
                    </div>
                </div>

                <h3>Dimension Breakdown</h3>
                <table class="data-table">
                    <thead>
                        <tr>
                            <th>Dimension</th>
                            <th>Score</th>
                            <th>Max</th>
                            <th>Progress</th>
                        </tr>
                    </thead>
                    <tbody>"""

            for dim_name, dim_data in self.scoring["dimension_scores"].items():
                label = dim_data["label"]
                s = dim_data["score"]
                m = dim_data["max_score"]
                pct = (s / m * 100) if m > 0 else 0
                bar_color = "#27ae60" if pct < 30 else "#f39c12" if pct < 60 else "#e74c3c"

                score_section += f"""
                        <tr>
                            <td>{label}</td>
                            <td>{s:.1f}</td>
                            <td>{m}</td>
                            <td>
                                <div class="progress-bar">
                                    <div class="progress-fill" style="width: {pct:.0f}%; background-color: {bar_color};"></div>
                                </div>
                            </td>
                        </tr>"""

            score_section += "</tbody></table>"

            # 建议
            if self.scoring.get("suggestions"):
                score_section += "<h3>Suggestions</h3><div class='suggestions'>"
                for sug in self.scoring["suggestions"]:
                    priority = sug.get("priority", "low")
                    priority_colors = {"high": "#e74c3c", "medium": "#f39c12", "low": "#27ae60"}
                    p_color = priority_colors.get(priority, "#95a5a6")
                    score_section += f"""
                    <div class="suggestion-item">
                        <span class="priority-badge" style="background-color: {p_color};">{priority.upper()}</span>
                        <p>{sug['message']}</p>
                    </div>"""
                score_section += "</div>"

            score_section += "</div>"

        # 隐私检测部分
        detection_section = ""
        if self.detection:
            overall = self.detection["overall_risk"]
            risk_colors = {
                "low": "#27ae60",
                "medium": "#f39c12",
                "high": "#e67e22",
                "critical": "#e74c3c",
            }
            overall_color = risk_colors.get(overall, "#95a5a6")

            detection_section = f"""
            <div class="section">
                <h2>Privacy Detection</h2>
                <div class="detection-summary">
                    <div class="summary-card" style="border-left: 4px solid {overall_color};">
                        <span class="summary-label">Overall Risk</span>
                        <span class="summary-value" style="color: {overall_color};">{overall.upper()}</span>
                    </div>
                    <div class="summary-card">
                        <span class="summary-label">Total Checks</span>
                        <span class="summary-value">{self.detection.get('total_checks', 0)}</span>
                    </div>
                    <div class="summary-card">
                        <span class="summary-label">High/Critical</span>
                        <span class="summary-value" style="color: #e74c3c;">{self.detection.get('high_risk_count', 0)}</span>
                    </div>
                    <div class="summary-card">
                        <span class="summary-label">Medium</span>
                        <span class="summary-value" style="color: #f39c12;">{self.detection.get('medium_risk_count', 0)}</span>
                    </div>
                    <div class="summary-card">
                        <span class="summary-label">Low</span>
                        <span class="summary-value" style="color: #27ae60;">{self.detection.get('low_risk_count', 0)}</span>
                    </div>
                </div>

                <h3>Detection Results</h3>
                <table class="data-table">
                    <thead>
                        <tr>
                            <th>Check</th>
                            <th>Risk Level</th>
                            <th>Description</th>
                            <th>Suggestion</th>
                        </tr>
                    </thead>
                    <tbody>"""

            for result in self.detection["results"]:
                risk = result["risk_level"]
                r_color = risk_colors.get(risk, "#95a5a6")
                desc = result["description"]
                suggestion = result["suggestion"]

                detection_section += f"""
                        <tr>
                            <td style="font-weight: 600;">{result['check_name']}</td>
                            <td><span class="risk-badge-sm" style="background-color: {r_color}; color: white; padding: 3px 10px; border-radius: 12px; font-size: 12px;">{risk.upper()}</span></td>
                            <td style="font-size: 13px;">{desc}</td>
                            <td style="font-size: 13px; color: #6c757d;">{suggestion}</td>
                        </tr>"""

            detection_section += "</tbody></table></div>"

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>GhostNav Fingerprint Report</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background-color: #f0f2f5;
            color: #2c3e50;
            line-height: 1.6;
            padding: 20px;
        }}
        .container {{
            max-width: 1100px;
            margin: 0 auto;
        }}
        .header {{
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
            color: white;
            padding: 30px 40px;
            border-radius: 12px;
            margin-bottom: 24px;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.15);
        }}
        .header h1 {{
            font-size: 28px;
            margin-bottom: 8px;
            font-weight: 700;
        }}
        .header .subtitle {{
            opacity: 0.8;
            font-size: 14px;
        }}
        .header .meta {{
            display: flex;
            gap: 20px;
            margin-top: 15px;
            font-size: 13px;
            opacity: 0.9;
        }}
        .header .meta span {{
            display: flex;
            align-items: center;
            gap: 5px;
        }}
        .section {{
            background: white;
            border-radius: 12px;
            padding: 30px;
            margin-bottom: 24px;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.06);
        }}
        .section h2 {{
            font-size: 22px;
            margin-bottom: 20px;
            padding-bottom: 12px;
            border-bottom: 2px solid #e9ecef;
            color: #1a1a2e;
        }}
        .section h3 {{
            font-size: 17px;
            margin: 20px 0 12px 0;
            color: #34495e;
        }}
        .data-table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 10px;
        }}
        .data-table th {{
            background-color: #1a1a2e;
            color: white;
            padding: 12px 15px;
            text-align: left;
            font-size: 13px;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        .data-table th:first-child {{
            border-radius: 8px 0 0 0;
        }}
        .data-table th:last-child {{
            border-radius: 0 8px 0 0;
        }}
        .data-table td {{
            padding: 10px 15px;
            border-bottom: 1px solid #e9ecef;
            font-size: 14px;
        }}
        .data-table tr:hover {{
            background-color: #f8f9fa;
        }}
        .score-container {{
            display: flex;
            align-items: center;
            gap: 30px;
            margin: 20px 0;
        }}
        .score-circle {{
            width: 120px;
            height: 120px;
            border-radius: 50%;
            border: 6px solid #e9ecef;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
        }}
        .score-number {{
            font-size: 36px;
            font-weight: 800;
            line-height: 1;
        }}
        .score-label {{
            font-size: 14px;
            color: #95a5a6;
            margin-top: 2px;
        }}
        .score-info {{
            flex: 1;
        }}
        .risk-badge {{
            display: inline-block;
            padding: 5px 16px;
            border-radius: 20px;
            color: white;
            font-weight: 700;
            font-size: 14px;
            letter-spacing: 1px;
            margin-bottom: 10px;
        }}
        .progress-bar {{
            width: 100%;
            height: 8px;
            background-color: #e9ecef;
            border-radius: 4px;
            overflow: hidden;
        }}
        .progress-fill {{
            height: 100%;
            border-radius: 4px;
            transition: width 0.3s ease;
        }}
        .suggestions {{
            margin-top: 10px;
        }}
        .suggestion-item {{
            display: flex;
            align-items: flex-start;
            gap: 12px;
            padding: 12px;
            margin-bottom: 8px;
            background-color: #f8f9fa;
            border-radius: 8px;
        }}
        .suggestion-item p {{
            font-size: 14px;
            color: #495057;
            margin: 0;
        }}
        .priority-badge {{
            display: inline-block;
            padding: 3px 10px;
            border-radius: 12px;
            color: white;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 0.5px;
            flex-shrink: 0;
            margin-top: 2px;
        }}
        .detection-summary {{
            display: flex;
            gap: 15px;
            margin: 20px 0;
            flex-wrap: wrap;
        }}
        .summary-card {{
            flex: 1;
            min-width: 140px;
            background: #f8f9fa;
            border-radius: 8px;
            padding: 15px;
            text-align: center;
        }}
        .summary-label {{
            display: block;
            font-size: 12px;
            color: #95a5a6;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 5px;
        }}
        .summary-value {{
            display: block;
            font-size: 22px;
            font-weight: 700;
            color: #2c3e50;
        }}
        .footer {{
            text-align: center;
            padding: 20px;
            color: #95a5a6;
            font-size: 13px;
        }}
        @media (max-width: 768px) {{
            .score-container {{
                flex-direction: column;
                text-align: center;
            }}
            .detection-summary {{
                flex-direction: column;
            }}
            .header .meta {{
                flex-direction: column;
                gap: 5px;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>GhostNav Fingerprint Report</h1>
            <div class="subtitle">Browser Fingerprint Analysis & Privacy Assessment</div>
            <div class="meta">
                <span>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</span>
                <span>Browser: {fp.get('browser_family', 'N/A')}</span>
                <span>OS: {fp.get('os_type', 'N/A')}</span>
                <span>Engine: GhostNav v1.0.0</span>
            </div>
        </div>

        <div class="section">
            <h2>Fingerprint Overview</h2>
            <table class="data-table">
                <thead>
                    <tr>
                        <th>Property</th>
                        <th>Value</th>
                    </tr>
                </thead>
                <tbody>
                    {overview_rows}
                </tbody>
            </table>
        </div>

        {score_section}

        {detection_section}

        <div class="footer">
            <p>Report generated by <strong>GhostNav v1.0.0</strong> &mdash; Lightweight Browser Fingerprint Engine</p>
        </div>
    </div>
</body>
</html>"""

        return html

    @staticmethod
    def _sanitize_fingerprint(fingerprint):
        """清理指纹数据用于 JSON 输出。

        Args:
            fingerprint: 原始指纹数据。

        Returns:
            清理后的指纹数据。
        """
        sanitized = {}
        for key, value in fingerprint.items():
            if isinstance(value, (str, int, float, bool, type(None))):
                sanitized[key] = value
            elif isinstance(value, list):
                sanitized[key] = value
            elif isinstance(value, dict):
                sanitized[key] = ReportGenerator._sanitize_fingerprint(value)
            else:
                sanitized[key] = str(value)
        return sanitized
