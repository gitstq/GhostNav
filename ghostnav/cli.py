"""
GhostNav - 命令行接口模块

提供命令行参数解析和子命令路由，支持以下命令：
- scan: 扫描当前指纹
- generate: 生成随机指纹
- detect: 检测隐私风险
- score: 评估指纹唯一性
- report: 生成完整报告
- batch: 批量生成指纹
"""

import argparse
import json
import sys
import os

from ghostnav.utils.formatters import (
    banner, section_header, sub_header, key_value, info, success,
    warning, error, bold, dim, bright_cyan, bright_green,
    render_table, progress_bar, set_color_enabled,
)
from ghostnav.core.collector import FingerprintCollector
from ghostnav.core.generator import FingerprintGenerator
from ghostnav.core.detector import PrivacyDetector
from ghostnav.core.scorer import FingerprintScorer
from ghostnav.core.reporter import ReportGenerator


def create_parser():
    """创建命令行参数解析器。

    Returns:
        argparse.ArgumentParser 实例。
    """
    parser = argparse.ArgumentParser(
        prog="ghostnav",
        description="GhostNav - Lightweight Browser Fingerprint Engine",
        epilog="Example: ghostnav report --browser chrome --os windows --format html",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "--no-color",
        action="store_true",
        default=False,
        help="Disable colored output",
    )

    parser.add_argument(
        "--version",
        action="version",
        version="GhostNav v1.0.0",
    )

    subparsers = parser.add_subparsers(
        dest="command",
        title="Commands",
        description="Available commands",
    )

    # scan 命令
    scan_parser = subparsers.add_parser(
        "scan",
        help="Scan and display current fingerprint",
        description="Scan and display browser fingerprint based on configuration",
    )
    scan_parser.add_argument(
        "--browser", "-b",
        choices=["chrome", "firefox", "safari", "edge"],
        default=None,
        help="Target browser type",
    )
    scan_parser.add_argument(
        "--os", "-o",
        choices=["windows", "macos", "linux", "android", "ios"],
        default=None,
        dest="os_type",
        help="Target operating system",
    )
    scan_parser.add_argument(
        "--format", "-f",
        choices=["terminal", "json", "markdown", "html"],
        default="terminal",
        help="Output format (default: terminal)",
    )
    scan_parser.add_argument(
        "--output", "-O",
        default=None,
        help="Output file path",
    )
    scan_parser.add_argument(
        "--seed", "-s",
        type=int,
        default=None,
        help="Random seed for reproducible results",
    )

    # generate 命令
    gen_parser = subparsers.add_parser(
        "generate",
        help="Generate a random fingerprint",
        description="Generate a realistic random browser fingerprint",
    )
    gen_parser.add_argument(
        "--browser", "-b",
        choices=["chrome", "firefox", "safari", "edge"],
        default=None,
        help="Target browser type",
    )
    gen_parser.add_argument(
        "--os", "-o",
        choices=["windows", "macos", "linux", "android", "ios"],
        default=None,
        dest="os_type",
        help="Target operating system",
    )
    gen_parser.add_argument(
        "--format", "-f",
        choices=["terminal", "json", "markdown", "html"],
        default="terminal",
        help="Output format (default: terminal)",
    )
    gen_parser.add_argument(
        "--output", "-O",
        default=None,
        help="Output file path",
    )
    gen_parser.add_argument(
        "--seed", "-s",
        type=int,
        default=None,
        help="Random seed for reproducible results",
    )

    # detect 命令
    detect_parser = subparsers.add_parser(
        "detect",
        help="Detect privacy risks",
        description="Detect privacy risks in a browser fingerprint",
    )
    detect_parser.add_argument(
        "--browser", "-b",
        choices=["chrome", "firefox", "safari", "edge"],
        default=None,
        help="Target browser type",
    )
    detect_parser.add_argument(
        "--os", "-o",
        choices=["windows", "macos", "linux", "android", "ios"],
        default=None,
        dest="os_type",
        help="Target operating system",
    )
    detect_parser.add_argument(
        "--format", "-f",
        choices=["terminal", "json", "markdown", "html"],
        default="terminal",
        help="Output format (default: terminal)",
    )
    detect_parser.add_argument(
        "--output", "-O",
        default=None,
        help="Output file path",
    )
    detect_parser.add_argument(
        "--seed", "-s",
        type=int,
        default=None,
        help="Random seed for reproducible results",
    )

    # score 命令
    score_parser = subparsers.add_parser(
        "score",
        help="Evaluate fingerprint uniqueness",
        description="Evaluate the uniqueness score of a browser fingerprint",
    )
    score_parser.add_argument(
        "--browser", "-b",
        choices=["chrome", "firefox", "safari", "edge"],
        default=None,
        help="Target browser type",
    )
    score_parser.add_argument(
        "--os", "-o",
        choices=["windows", "macos", "linux", "android", "ios"],
        default=None,
        dest="os_type",
        help="Target operating system",
    )
    score_parser.add_argument(
        "--format", "-f",
        choices=["terminal", "json", "markdown", "html"],
        default="terminal",
        help="Output format (default: terminal)",
    )
    score_parser.add_argument(
        "--output", "-O",
        default=None,
        help="Output file path",
    )
    score_parser.add_argument(
        "--seed", "-s",
        type=int,
        default=None,
        help="Random seed for reproducible results",
    )

    # report 命令
    report_parser = subparsers.add_parser(
        "report",
        help="Generate a complete report",
        description="Generate a complete fingerprint analysis report",
    )
    report_parser.add_argument(
        "--browser", "-b",
        choices=["chrome", "firefox", "safari", "edge"],
        default=None,
        help="Target browser type",
    )
    report_parser.add_argument(
        "--os", "-o",
        choices=["windows", "macos", "linux", "android", "ios"],
        default=None,
        dest="os_type",
        help="Target operating system",
    )
    report_parser.add_argument(
        "--format", "-f",
        choices=["terminal", "json", "markdown", "html"],
        default="terminal",
        help="Output format (default: terminal)",
    )
    report_parser.add_argument(
        "--output", "-O",
        default=None,
        help="Output file path",
    )
    report_parser.add_argument(
        "--seed", "-s",
        type=int,
        default=None,
        help="Random seed for reproducible results",
    )

    # batch 命令
    batch_parser = subparsers.add_parser(
        "batch",
        help="Batch generate fingerprints",
        description="Generate multiple fingerprints at once",
    )
    batch_parser.add_argument(
        "count",
        type=int,
        help="Number of fingerprints to generate",
    )
    batch_parser.add_argument(
        "--browser", "-b",
        choices=["chrome", "firefox", "safari", "edge"],
        default=None,
        help="Target browser type",
    )
    batch_parser.add_argument(
        "--os", "-o",
        choices=["windows", "macos", "linux", "android", "ios"],
        default=None,
        dest="os_type",
        help="Target operating system",
    )
    batch_parser.add_argument(
        "--output", "-O",
        default=None,
        help="Output file path (JSON)",
    )
    batch_parser.add_argument(
        "--seed", "-s",
        type=int,
        default=None,
        help="Random seed for reproducible results",
    )

    return parser


def _build_config(args):
    """从命令行参数构建配置字典。

    Args:
        args: 命令行参数。

    Returns:
        配置字典。
    """
    config = {}
    if hasattr(args, "browser") and args.browser:
        config["browser"] = args.browser
    if hasattr(args, "os_type") and args.os_type:
        config["os_type"] = args.os_type
    return config


def _get_format(args):
    """获取输出格式。

    Args:
        args: 命令行参数。

    Returns:
        格式字符串。
    """
    return getattr(args, "format", "terminal") or "terminal"


def _write_output(content, filepath):
    """将内容写入文件。

    Args:
        content: 要写入的内容。
        filepath: 文件路径。
    """
    try:
        dir_path = os.path.dirname(filepath)
        if dir_path:
            os.makedirs(dir_path, exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        print(success(f"Report saved to: {filepath}"))
    except (IOError, OSError) as e:
        print(error(f"Failed to write output: {e}"))
        sys.exit(1)


def cmd_scan(args):
    """执行 scan 命令。

    Args:
        args: 命令行参数。
    """
    config = _build_config(args)
    collector = FingerprintCollector(config=config, seed=args.seed)
    fingerprint = collector.collect_all()

    format_type = _get_format(args)

    reporter = ReportGenerator(fingerprint)
    output = reporter.generate(format_type)

    if args.output:
        _write_output(output, args.output)
    else:
        print(output)


def cmd_generate(args):
    """执行 generate 命令。

    Args:
        args: 命令行参数。
    """
    config = _build_config(args)
    generator = FingerprintGenerator(
        browser=config.get("browser"),
        os_type=config.get("os_type"),
        seed=args.seed,
    )
    fingerprint = generator.generate(config)

    format_type = _get_format(args)

    reporter = ReportGenerator(fingerprint)
    output = reporter.generate(format_type)

    if args.output:
        _write_output(output, args.output)
    else:
        print(output)


def cmd_detect(args):
    """执行 detect 命令。

    Args:
        args: 命令行参数。
    """
    config = _build_config(args)
    collector = FingerprintCollector(config=config, seed=args.seed)
    fingerprint = collector.collect_all()

    detector = PrivacyDetector(fingerprint)
    detection = detector.detect_all()

    format_type = _get_format(args)

    reporter = ReportGenerator(fingerprint, detection=detection)
    output = reporter.generate(format_type)

    if args.output:
        _write_output(output, args.output)
    else:
        print(output)


def cmd_score(args):
    """执行 score 命令。

    Args:
        args: 命令行参数。
    """
    config = _build_config(args)
    collector = FingerprintCollector(config=config, seed=args.seed)
    fingerprint = collector.collect_all()

    scorer = FingerprintScorer(fingerprint)
    scoring = scorer.score()

    format_type = _get_format(args)

    reporter = ReportGenerator(fingerprint, scoring=scoring)
    output = reporter.generate(format_type)

    if args.output:
        _write_output(output, args.output)
    else:
        print(output)


def cmd_report(args):
    """执行 report 命令。

    Args:
        args: 命令行参数。
    """
    config = _build_config(args)
    collector = FingerprintCollector(config=config, seed=args.seed)
    fingerprint = collector.collect_all()

    detector = PrivacyDetector(fingerprint)
    detection = detector.detect_all()

    scorer = FingerprintScorer(fingerprint)
    scoring = scorer.score()

    format_type = _get_format(args)

    reporter = ReportGenerator(fingerprint, detection=detection, scoring=scoring)
    output = reporter.generate(format_type)

    if args.output:
        _write_output(output, args.output)
    else:
        print(output)


def cmd_batch(args):
    """执行 batch 命令。

    Args:
        args: 命令行参数。
    """
    config = _build_config(args)
    generator = FingerprintGenerator(
        browser=config.get("browser"),
        os_type=config.get("os_type"),
        seed=args.seed,
    )

    count = args.count
    print(info(f"Generating {count} fingerprints..."))

    fingerprints = generator.generate_batch(count, config)

    # 输出摘要
    print(success(f"Generated {len(fingerprints)} fingerprints"))
    print("")

    # 统计浏览器和操作系统分布
    browser_counts = {}
    os_counts = {}
    for fp in fingerprints:
        b = fp.get("browser_family", "unknown")
        o = fp.get("os_type", "unknown")
        browser_counts[b] = browser_counts.get(b, 0) + 1
        os_counts[o] = os_counts.get(o, 0) + 1

    print(sub_header("Distribution"))
    headers = ["Category", "Type", "Count"]
    rows = []
    for b, c in sorted(browser_counts.items()):
        rows.append(["Browser", b, str(c)])
    for o, c in sorted(os_counts.items()):
        rows.append(["OS", o, str(c)])
    print(render_table(headers, rows))

    # 保存到文件
    output_path = args.output
    if output_path:
        try:
            dir_path = os.path.dirname(output_path)
            if dir_path:
                os.makedirs(dir_path, exist_ok=True)
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(fingerprints, f, indent=2, ensure_ascii=False, default=str)
            print(success(f"Saved to: {output_path}"))
        except (IOError, OSError) as e:
            print(error(f"Failed to save: {e}"))
            sys.exit(1)
    else:
        # 如果没有指定输出文件，输出 JSON 到标准输出
        output = json.dumps(fingerprints, indent=2, ensure_ascii=False, default=str)
        print(output)


def main(argv=None):
    """CLI 主入口函数。

    Args:
        argv: 命令行参数列表，None 则使用 sys.argv。
    """
    parser = create_parser()
    args = parser.parse_args(argv)

    # 处理颜色设置
    if args.no_color:
        set_color_enabled(False)

    # 显示横幅（仅在无子命令时）
    if not args.command:
        print(banner())
        parser.print_help()
        return

    # 路由到对应的命令处理函数
    command_map = {
        "scan": cmd_scan,
        "generate": cmd_generate,
        "detect": cmd_detect,
        "score": cmd_score,
        "report": cmd_report,
        "batch": cmd_batch,
    }

    handler = command_map.get(args.command)
    if handler:
        handler(args)
    else:
        print(error(f"Unknown command: {args.command}"))
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
