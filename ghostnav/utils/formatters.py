"""
GhostNav - 输出格式化工具模块

提供终端彩色输出、表格渲染、进度条等格式化功能。
使用 ANSI 转义码实现跨平台的终端美化。
"""

import sys
import os


# ============================================================
# ANSI 颜色代码
# ============================================================

class Colors:
    """ANSI 终端颜色代码常量。"""

    # 重置
    RESET = "\033[0m"

    # 前景色
    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    GRAY = "\033[90m"
    BRIGHT_RED = "\033[91m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_YELLOW = "\033[93m"
    BRIGHT_BLUE = "\033[94m"
    BRIGHT_MAGENTA = "\033[95m"
    BRIGHT_CYAN = "\033[96m"
    BRIGHT_WHITE = "\033[97m"

    # 背景色
    BG_BLACK = "\033[40m"
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"
    BG_MAGENTA = "\033[45m"
    BG_CYAN = "\033[46m"
    BG_WHITE = "\033[47m"

    # 样式
    BOLD = "\033[1m"
    DIM = "\033[2m"
    ITALIC = "\033[3m"
    UNDERLINE = "\033[4m"
    BLINK = "\033[5m"
    REVERSE = "\033[7m"
    HIDDEN = "\033[8m"

    # 组合样式
    BOLD_RED = "\033[1;31m"
    BOLD_GREEN = "\033[1;32m"
    BOLD_YELLOW = "\033[1;33m"
    BOLD_BLUE = "\033[1;34m"
    BOLD_CYAN = "\033[1;36m"
    BOLD_WHITE = "\033[1;37m"


def supports_color():
    """检测终端是否支持颜色输出。

    Returns:
        bool: 是否支持 ANSI 颜色。
    """
    if os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("GHOSTNAV_NO_COLOR"):
        return False
    if sys.platform == "win32":
        # Windows 10+ 支持 ANSI
        return os.environ.get("WT_SESSION") is not None or \
               os.environ.get("ANSICON") is not None or \
               "256color" in os.environ.get("TERM", "")
    if not hasattr(sys.stdout, "isatty"):
        return False
    return sys.stdout.isatty()


# 全局颜色支持标志
_COLOR_ENABLED = None


def color_enabled():
    """获取当前颜色启用状态。

    Returns:
        bool: 颜色是否启用。
    """
    global _COLOR_ENABLED
    if _COLOR_ENABLED is None:
        _COLOR_ENABLED = supports_color()
    return _COLOR_ENABLED


def set_color_enabled(enabled):
    """设置颜色启用状态。

    Args:
        enabled: 是否启用颜色。
    """
    global _COLOR_ENABLED
    _COLOR_ENABLED = enabled


def style(text, *styles):
    """为文本应用 ANSI 样式。

    Args:
        text: 要样式化的文本。
        *styles: ANSI 样式代码。

    Returns:
        样式化后的文本。
    """
    if not color_enabled():
        return text
    return "".join(styles) + text + Colors.RESET


def bold(text):
    """加粗文本。"""
    return style(text, Colors.BOLD)


def dim(text):
    """暗淡文本。"""
    return style(text, Colors.DIM)


def red(text):
    """红色文本。"""
    return style(text, Colors.RED)


def green(text):
    """绿色文本。"""
    return style(text, Colors.GREEN)


def yellow(text):
    """黄色文本。"""
    return style(text, Colors.YELLOW)


def blue(text):
    """蓝色文本。"""
    return style(text, Colors.BLUE)


def magenta(text):
    """品红色文本。"""
    return style(text, Colors.MAGENTA)


def cyan(text):
    """青色文本。"""
    return style(text, Colors.CYAN)


def bright_red(text):
    """亮红色文本。"""
    return style(text, Colors.BRIGHT_RED)


def bright_green(text):
    """亮绿色文本。"""
    return style(text, Colors.BRIGHT_GREEN)


def bright_yellow(text):
    """亮黄色文本。"""
    return style(text, Colors.BRIGHT_YELLOW)


def bright_blue(text):
    """亮蓝色文本。"""
    return style(text, Colors.BRIGHT_BLUE)


def bright_cyan(text):
    """亮青色文本。"""
    return style(text, Colors.BRIGHT_CYAN)


def gray(text):
    """灰色文本。"""
    return style(text, Colors.GRAY)


def underline(text):
    """下划线文本。"""
    return style(text, Colors.UNDERLINE)


def bold_red(text):
    """加粗红色文本。"""
    return style(text, Colors.BOLD_RED)


def bold_green(text):
    """加粗绿色文本。"""
    return style(text, Colors.BOLD_GREEN)


def bold_yellow(text):
    """加粗黄色文本。"""
    return style(text, Colors.BOLD_YELLOW)


def bold_blue(text):
    """加粗蓝色文本。"""
    return style(text, Colors.BOLD_BLUE)


def bold_cyan(text):
    """加粗青色文本。"""
    return style(text, Colors.BOLD_CYAN)


# ============================================================
# 风险等级颜色映射
# ============================================================

RISK_COLORS = {
    "low": green,
    "medium": yellow,
    "high": bright_red,
    "critical": bold_red,
}

RISK_LABELS = {
    "low": "LOW",
    "medium": "MEDIUM",
    "high": "HIGH",
    "critical": "CRITICAL",
}


def risk_badge(level):
    """生成风险等级标签。

    Args:
        level: 风险等级 (low/medium/high/critical)。

    Returns:
        带颜色的风险等级标签字符串。
    """
    color_func = RISK_COLORS.get(level, gray)
    label = RISK_LABELS.get(level, level.upper())
    return color_func(f"[{label}]")


# ============================================================
# 表格渲染
# ============================================================

def render_table(headers, rows, column_widths=None, padding=2):
    """渲染一个简单的终端表格。

    Args:
        headers: 表头列表。
        rows: 数据行列表（每行为一个列表）。
        column_widths: 各列宽度，None 则自动计算。
        padding: 列内边距。

    Returns:
        表格字符串。
    """
    if not rows and not headers:
        return ""

    # 计算列宽
    if column_widths is None:
        column_widths = []
        for i, header in enumerate(headers):
            max_width = len(header)
            for row in rows:
                if i < len(row):
                    cell_str = str(row[i])
                    # 计算可见字符宽度（去除 ANSI 转义码）
                    visible_len = len(strip_ansi(cell_str))
                    max_width = max(max_width, visible_len)
            column_widths.append(max_width + padding * 2)

    # 构建分隔线
    separator = "+" + "+".join("-" * w for w in column_widths) + "+"

    # 构建表头
    header_line = "|"
    for i, header in enumerate(headers):
        content = str(header)
        total_width = column_widths[i]
        content_visible = len(strip_ansi(content))
        left_pad = (total_width - content_visible) // 2
        right_pad = total_width - content_visible - left_pad
        header_line += " " * left_pad + bold(content) + " " * right_pad + "|"

    # 构建数据行
    data_lines = []
    for row in rows:
        line = "|"
        for i, cell in enumerate(row):
            content = str(cell)
            visible_len = len(strip_ansi(content))
            total_width = column_widths[i]
            line += content + " " * (total_width - visible_len) + "|"
        data_lines.append(line)

    return separator + "\n" + header_line + "\n" + separator + "\n" + \
           "\n".join(data_lines) + "\n" + separator


def strip_ansi(text):
    """去除文本中的 ANSI 转义码。

    Args:
        text: 包含 ANSI 码的文本。

    Returns:
        纯文本。
    """
    import re
    ansi_escape = re.compile(r'\033\[[0-9;]*m')
    return ansi_escape.sub('', text)


# ============================================================
# 进度条
# ============================================================

def progress_bar(current, total, width=40, prefix="", suffix=""):
    """生成文本进度条。

    Args:
        current: 当前进度。
        total: 总量。
        width: 进度条宽度（字符数）。
        prefix: 进度条前缀文本。
        suffix: 进度条后缀文本。

    Returns:
        进度条字符串。
    """
    if total == 0:
        percent = 100.0
    else:
        percent = current / total * 100

    filled = int(width * current / total) if total > 0 else width
    bar = green("\u2588" * filled) + gray("\u2591" * (width - filled))
    return f"{prefix} {bar} {percent:.1f}% {suffix}"


# ============================================================
# 其他格式化工具
# ============================================================

def section_header(title, char="=", width=60):
    """生成章节标题。

    Args:
        title: 标题文本。
        char: 分隔线字符。
        width: 总宽度。

    Returns:
        格式化的标题字符串。
    """
    line = char * width
    return f"\n{bold_cyan(title)}\n{dim(line)}"


def sub_header(title, char="-", width=60):
    """生成子标题。

    Args:
        title: 标题文本。
        char: 分隔线字符。
        width: 总宽度。

    Returns:
        格式化的子标题字符串。
    """
    line = char * width
    return f"\n{bold(title)}\n{gray(line)}"


def key_value(key, value, key_color=None):
    """格式化键值对输出。

    Args:
        key: 键名。
        value: 值。
        key_color: 键名颜色函数。

    Returns:
        格式化的键值对字符串。
    """
    if key_color is None:
        key_color = bright_cyan
    return f"  {key_color(str(key) + ':'):<30} {value}"


def info(message):
    """输出信息消息。"""
    return blue("[INFO]") + f" {message}"


def success(message):
    """输出成功消息。"""
    return green("[OK]") + f" {message}"


def warning(message):
    """输出警告消息。"""
    return yellow("[WARN]") + f" {message}"


def error(message):
    """输出错误消息。"""
    return red("[ERROR]") + f" {message}"


def banner():
    """生成 GhostNav 的 ASCII 横幅。

    Returns:
        ASCII 横幅字符串。
    """
    lines = [
        "",
        bold_cyan("  ╔══════════════════════════════════════════════╗"),
        bold_cyan("  ║") + bold("          GhostNav  v1.0.0              ") + bold_cyan("║"),
        bold_cyan("  ║") + dim("  Lightweight Browser Fingerprint Engine   ") + bold_cyan("║"),
        bold_cyan("  ╚══════════════════════════════════════════════╝"),
        "",
    ]
    return "\n".join(lines)


def score_meter(score, width=30):
    """生成评分仪表盘。

    Args:
        score: 评分值 (0-100)。
        width: 仪表盘宽度。

    Returns:
        仪表盘字符串。
    """
    filled = int(width * score / 100)
    if score < 30:
        color = green
        label = "LOW RISK"
    elif score < 60:
        color = yellow
        label = "MEDIUM RISK"
    elif score < 80:
        color = bright_yellow
        label = "HIGH RISK"
    else:
        color = bright_red
        label = "CRITICAL RISK"

    bar = color("\u2588" * filled) + gray("\u2591" * (width - filled))
    return f"  [{bar}] {bold(str(score))}/100 {color(label)}"
