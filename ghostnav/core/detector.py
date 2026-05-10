"""
GhostNav - 隐私检测器

检测浏览器指纹中的隐私泄露风险，包括 WebRTC IP 泄露、
Canvas/WebGL/AudioContext 指纹唯一性、字体枚举等风险，
并给出风险等级和修复建议。
"""

import hashlib
import math
import random

from ghostnav.utils import fingerprint_db as fdb


# 风险等级定义
RISK_LEVELS = {
    "low": {"score": 1, "label": "低风险", "color": "#27ae60"},
    "medium": {"score": 2, "label": "中风险", "color": "#f39c12"},
    "high": {"score": 3, "label": "高风险", "color": "#e74c3c"},
    "critical": {"score": 4, "label": "严重风险", "color": "#c0392b"},
}


class PrivacyDetector:
    """浏览器隐私风险检测器。

    分析浏览器指纹数据，检测多种隐私泄露风险，
    并给出风险等级和修复建议。

    Attributes:
        fingerprint: 待检测的指纹数据。
    """

    def __init__(self, fingerprint):
        """初始化隐私检测器。

        Args:
            fingerprint: 浏览器指纹数据字典。
        """
        self.fingerprint = fingerprint
        self.results = []

    def detect_all(self):
        """执行所有隐私风险检测。

        Returns:
            包含所有检测结果和总体评估的字典。
        """
        self.results = []

        # 执行各项检测
        self._detect_webrtc_leak()
        self._detect_canvas_uniqueness()
        self._detect_webgl_uniqueness()
        self._detect_audio_context()
        self._detect_font_enumeration()
        self._detect_plugin_enumeration()
        self._detect_language_timezone_inconsistency()
        self._detect_dnt_setting()

        # 计算总体风险
        overall_risk = self._calculate_overall_risk()

        return {
            "results": self.results,
            "overall_risk": overall_risk,
            "total_checks": len(self.results),
            "high_risk_count": sum(
                1 for r in self.results if r["risk_level"] in ("high", "critical")
            ),
            "medium_risk_count": sum(
                1 for r in self.results if r["risk_level"] == "medium"
            ),
            "low_risk_count": sum(
                1 for r in self.results if r["risk_level"] == "low"
            ),
        }

    def detect_specific(self, check_names):
        """执行指定的隐私风险检测。

        Args:
            check_names: 要执行的检测名称列表。

        Returns:
            包含检测结果和总体评估的字典。
        """
        self.results = []

        check_map = {
            "webrtc": self._detect_webrtc_leak,
            "canvas": self._detect_canvas_uniqueness,
            "webgl": self._detect_webgl_uniqueness,
            "audio": self._detect_audio_context,
            "fonts": self._detect_font_enumeration,
            "plugins": self._detect_plugin_enumeration,
            "language_timezone": self._detect_language_timezone_inconsistency,
            "dnt": self._detect_dnt_setting,
        }

        for name in check_names:
            check_func = check_map.get(name)
            if check_func:
                check_func()

        overall_risk = self._calculate_overall_risk()

        return {
            "results": self.results,
            "overall_risk": overall_risk,
            "total_checks": len(self.results),
        }

    def _detect_webrtc_leak(self):
        """检测 WebRTC IP 泄露风险。

        WebRTC 可能会泄露本地 IP 地址，即使在使用 VPN 时。
        由于我们无法实际检测 WebRTC，这里基于配置进行模拟评估。
        """
        # 模拟检测：基于浏览器类型评估风险
        browser = self.fingerprint.get("browser_family", "chrome")
        os_type = self.fingerprint.get("os_type", "windows")

        # Firefox 默认有更好的 WebRTC 保护
        if browser == "firefox":
            risk_level = "low"
            description = "Firefox 默认启用了 WebRTC IP 泄露保护策略。"
            suggestion = "保持默认设置即可。可在 about:config 中确认" \
                         "media.peerconnection.enabled 设置。"
        else:
            risk_level = "high"
            description = "当前浏览器配置可能存在 WebRTC IP 泄露风险，" \
                         "WebRTC 可能绕过 VPN/代理暴露真实 IP 地址。"
            suggestion = "使用浏览器扩展（如 uBlock Origin）禁用 WebRTC，" \
                         "或在浏览器设置中关闭 WebRTC 功能。"

        self.results.append({
            "check_name": "WebRTC IP 泄露检测",
            "risk_level": risk_level,
            "description": description,
            "suggestion": suggestion,
            "details": {
                "browser": browser,
                "os_type": os_type,
            },
        })

    def _detect_canvas_uniqueness(self):
        """检测 Canvas 指纹唯一性。

        Canvas 指纹是追踪者最常用的技术之一。
        不同的硬件和软件组合会产生独特的 Canvas 渲染结果。
        """
        canvas_hash = self.fingerprint.get("canvas_hash", "")

        if not canvas_hash:
            risk_level = "low"
            description = "未检测到 Canvas 指纹数据。"
            suggestion = "无需处理。"
        else:
            # 模拟唯一性评估：基于哈希值的熵
            entropy = self._calculate_hash_entropy(canvas_hash)
            if entropy > 4.0:
                risk_level = "high"
                description = (
                    f"Canvas 指纹具有高唯一性（熵值: {entropy:.2f} bits），"
                    f"可能被用于跨站追踪。"
                )
                suggestion = (
                    "使用 Canvas 指纹随机化工具（如 CanvasBlocker），"
                    "或使用 Tor Browser 等隐私浏览器。"
                )
            elif entropy > 3.0:
                risk_level = "medium"
                description = (
                    f"Canvas 指纹具有中等唯一性（熵值: {entropy:.2f} bits），"
                    f"存在一定的追踪风险。"
                )
                suggestion = (
                    "考虑使用随机化 Canvas 指纹的浏览器扩展。"
                )
            else:
                risk_level = "low"
                description = (
                    f"Canvas 指纹唯一性较低（熵值: {entropy:.2f} bits），"
                    f"追踪风险较小。"
                )
                suggestion = "当前风险较低，无需特殊处理。"

        self.results.append({
            "check_name": "Canvas 指纹唯一性检测",
            "risk_level": risk_level,
            "description": description,
            "suggestion": suggestion,
            "details": {
                "canvas_hash": canvas_hash[:16] + "..." if canvas_hash else "N/A",
                "entropy": entropy if canvas_hash else 0,
            },
        })

    def _detect_webgl_uniqueness(self):
        """检测 WebGL 指纹唯一性。

        WebGL 渲染器和供应商信息可以精确识别 GPU 型号。
        """
        webgl_vendor = self.fingerprint.get("webgl_vendor", "")
        webgl_renderer = self.fingerprint.get("webgl_renderer", "")

        if not webgl_renderer:
            risk_level = "low"
            description = "未检测到 WebGL 指纹数据。"
            suggestion = "无需处理。"
        else:
            # 检查是否使用了通用渲染器（隐私保护标志）
            generic_renderers = ["Google SwiftShader", "llvmpipe"]
            is_generic = any(
                gen in webgl_renderer for gen in generic_renderers
            )

            if is_generic:
                risk_level = "low"
                description = (
                    f"WebGL 使用通用渲染器（{webgl_renderer}），"
                    f"已启用隐私保护。"
                )
                suggestion = "当前配置良好，保持现状即可。"
            else:
                risk_level = "high"
                description = (
                    f"WebGL 暴露了具体的 GPU 信息：{webgl_renderer}，"
                    f"可用于精确识别设备。"
                )
                suggestion = (
                    "使用 WebGL 指纹保护扩展，或在浏览器中禁用 WebGL。"
                    "Firefox 可在 about:config 中设置"
                    "webgl.disabled 为 true。"
                )

        self.results.append({
            "check_name": "WebGL 指纹唯一性检测",
            "risk_level": risk_level,
            "description": description,
            "suggestion": suggestion,
            "details": {
                "webgl_vendor": webgl_vendor,
                "webgl_renderer": webgl_renderer[:60] + "..." if len(webgl_renderer) > 60 else webgl_renderer,
            },
        })

    def _detect_audio_context(self):
        """检测 AudioContext 指纹。

        AudioContext 指纹利用音频处理管线的微小差异来识别浏览器。
        """
        audio_hash = self.fingerprint.get("audio_hash", "")

        if not audio_hash:
            risk_level = "low"
            description = "未检测到 AudioContext 指纹数据。"
            suggestion = "无需处理。"
        else:
            risk_level = "medium"
            description = (
                "检测到 AudioContext 指纹，该技术利用音频处理管线的"
                "微小差异来识别浏览器实例。"
            )
            suggestion = (
                "使用 Tor Browser 或启用音频指纹随机化的扩展。"
                "Firefox 可在 about:config 中设置"
                "media.audioctx_fingerprinting_resistance 为 true。"
            )

        self.results.append({
            "check_name": "AudioContext 指纹检测",
            "risk_level": risk_level,
            "description": description,
            "suggestion": suggestion,
            "details": {
                "audio_hash": audio_hash[:16] + "..." if audio_hash else "N/A",
            },
        })

    def _detect_font_enumeration(self):
        """检测字体枚举风险。

        安装的字体列表可以高度唯一地标识一台设备。
        """
        fonts = self.fingerprint.get("fonts", [])
        font_count = self.fingerprint.get("font_count", len(fonts))

        if font_count == 0:
            risk_level = "low"
            description = "未检测到字体枚举数据。"
            suggestion = "无需处理。"
        elif font_count < 20:
            risk_level = "low"
            description = (
                f"检测到 {font_count} 个字体，字体列表较小，"
                f"唯一性风险较低。"
            )
            suggestion = "当前风险较低，保持现状即可。"
        elif font_count < 50:
            risk_level = "medium"
            description = (
                f"检测到 {font_count} 个字体，字体列表中等规模，"
                f"可能存在一定的追踪风险。"
            )
            suggestion = (
                "限制 JavaScript 字体枚举访问，"
                "或使用字体指纹保护扩展。"
            )
        else:
            risk_level = "high"
            description = (
                f"检测到 {font_count} 个字体，大量字体暴露"
                f"会显著增加浏览器指纹的唯一性。"
            )
            suggestion = (
                "使用字体指纹随机化工具，"
                "或在浏览器中限制字体访问权限。"
            )

        self.results.append({
            "check_name": "字体枚举检测",
            "risk_level": risk_level,
            "description": description,
            "suggestion": suggestion,
            "details": {
                "font_count": font_count,
                "sample_fonts": fonts[:5] if fonts else [],
            },
        })

    def _detect_plugin_enumeration(self):
        """检测浏览器插件枚举风险。

        插件列表可以用于识别浏览器，但现代浏览器已大幅减少插件暴露。
        """
        plugins = self.fingerprint.get("plugins", [])
        plugin_count = self.fingerprint.get("plugin_count", len(plugins))

        if plugin_count == 0:
            risk_level = "low"
            description = (
                "未检测到浏览器插件，现代浏览器默认不暴露插件列表，"
                "隐私风险较低。"
            )
            suggestion = "保持当前配置即可。"
        elif plugin_count <= 3:
            risk_level = "low"
            description = (
                f"检测到 {plugin_count} 个插件（标准浏览器插件），"
                f"隐私风险较低。"
            )
            suggestion = "保持当前配置即可。"
        else:
            risk_level = "medium"
            description = (
                f"检测到 {plugin_count} 个插件，"
                f"较多的插件可能增加指纹唯一性。"
            )
            suggestion = "移除不必要的浏览器插件和扩展。"

        self.results.append({
            "check_name": "浏览器插件枚举检测",
            "risk_level": risk_level,
            "description": description,
            "suggestion": suggestion,
            "details": {
                "plugin_count": plugin_count,
                "plugins": plugins[:3] if plugins else [],
            },
        })

    def _detect_language_timezone_inconsistency(self):
        """检测语言和时区不一致。

        语言和时区不匹配可能表明用户正在使用 VPN 或代理。
        """
        language = self.fingerprint.get("language", "")
        timezone = self.fingerprint.get("timezone", "")

        if not language or not timezone:
            risk_level = "low"
            description = "无法检测语言/时区一致性（数据缺失）。"
            suggestion = "确保浏览器语言和时区设置一致。"
        else:
            # 定义语言和时区的合理映射
            language_tz_map = {
                "en-US": ["America/New_York", "America/Chicago",
                          "America/Denver", "America/Los_Angeles",
                          "America/Toronto"],
                "en-GB": ["Europe/London"],
                "zh-CN": ["Asia/Shanghai", "Asia/Hong_Kong", "Asia/Taipei"],
                "zh-TW": ["Asia/Taipei", "Asia/Shanghai"],
                "ja-JP": ["Asia/Tokyo"],
                "ko-KR": ["Asia/Seoul"],
                "de-DE": ["Europe/Berlin", "Europe/Amsterdam"],
                "fr-FR": ["Europe/Paris"],
                "es-ES": ["Europe/Madrid", "America/Mexico_City",
                          "America/Argentina/Buenos_Aires"],
                "ru-RU": ["Europe/Moscow"],
                "pt-BR": ["America/Sao_Paulo"],
                "hi-IN": ["Asia/Kolkata"],
                "ar-SA": ["Asia/Dubai"],
                "it-IT": ["Europe/Rome"],
            }

            expected_tzs = language_tz_map.get(language, [])
            if expected_tzs and timezone in expected_tzs:
                risk_level = "low"
                description = (
                    f"语言（{language}）和时区（{timezone}）匹配，"
                    f"一致性良好。"
                )
                suggestion = "保持当前配置即可。"
            elif expected_tzs:
                risk_level = "medium"
                description = (
                    f"语言（{language}）和时区（{timezone}）不匹配，"
                    f"可能表明正在使用 VPN 或代理。"
                )
                suggestion = (
                    "如果使用 VPN，建议将浏览器时区设置为"
                    "VPN 出口节点的时区以保持一致。"
                )
            else:
                risk_level = "low"
                description = f"语言（{language}）的时区映射未知，无法评估。"
                suggestion = "确保语言和时区设置合理匹配。"

        self.results.append({
            "check_name": "语言/时区一致性检测",
            "risk_level": risk_level,
            "description": description,
            "suggestion": suggestion,
            "details": {
                "language": language,
                "timezone": timezone,
            },
        })

    def _detect_dnt_setting(self):
        """检测 Do Not Track 设置。

        DNT 头本身可能成为指纹的一部分（启用 DNT 的用户较少）。
        """
        dnt = self.fingerprint.get("dnt")
        dnt_enabled = self.fingerprint.get("dnt_enabled", False)

        if dnt is None:
            risk_level = "medium"
            description = (
                "Do Not Track 未设置。虽然 DNT 的实际效果有限，"
                "但启用它可以向网站表达隐私偏好。"
            )
            suggestion = (
                "在浏览器设置中启用 '请求不跟踪'（Do Not Track），"
                "或使用全局隐私控制（GPC）扩展。"
            )
        elif dnt == "1":
            risk_level = "low"
            description = (
                "Do Not Track 已启用。注意：启用 DNT 本身可能"
                "使你的浏览器在统计上更容易被识别。"
            )
            suggestion = (
                "DNT 已启用。建议同时使用全局隐私控制（GPC）"
                "以获得更好的隐私保护。"
            )
        else:
            risk_level = "medium"
            description = (
                "Do Not Track 被明确禁用（DNT=0），"
                "网站可能会记录此偏好。"
            )
            suggestion = (
                "建议启用 Do Not Track 或保持未设置状态，"
                "避免明确拒绝追踪。"
            )

        self.results.append({
            "check_name": "DNT 设置检测",
            "risk_level": risk_level,
            "description": description,
            "suggestion": suggestion,
            "details": {
                "dnt": dnt,
                "dnt_enabled": dnt_enabled,
            },
        })

    def _calculate_overall_risk(self):
        """计算总体风险等级。

        Returns:
            总体风险等级字符串。
        """
        if not self.results:
            return "low"

        risk_scores = [
            RISK_LEVELS.get(r["risk_level"], RISK_LEVELS["low"])["score"]
            for r in self.results
        ]

        avg_score = sum(risk_scores) / len(risk_scores)

        # 检查是否有严重风险
        has_critical = any(r["risk_level"] == "critical" for r in self.results)
        has_high = any(r["risk_level"] == "high" for r in self.results)

        if has_critical or avg_score >= 3.5:
            return "critical"
        elif has_high or avg_score >= 2.5:
            return "high"
        elif avg_score >= 1.5:
            return "medium"
        else:
            return "low"

    @staticmethod
    def _calculate_hash_entropy(hash_str):
        """计算哈希字符串的熵值。

        Args:
            hash_str: 哈希字符串。

        Returns:
            熵值（bits）。
        """
        if not hash_str:
            return 0.0

        # 计算字符频率
        freq = {}
        for char in hash_str:
            freq[char] = freq.get(char, 0) + 1

        # 计算香农熵
        length = len(hash_str)
        entropy = 0.0
        for count in freq.values():
            probability = count / length
            if probability > 0:
                entropy -= probability * math.log2(probability)

        return entropy
