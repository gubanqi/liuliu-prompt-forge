"""Compare captured JSON responses locally. Does not invoke a model."""
import argparse
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path
import sys


def unique(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("重复键")
        obj[key] = value
    return obj


def reject(value):
    raise ValueError("非标准数字")


def parse(text):
    return json.loads(text, object_pairs_hook=unique, parse_constant=reject,
                      parse_int=Decimal, parse_float=Decimal)


def equal(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(equal(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(equal(x, y) for x, y in zip(a, b))
    return a == b


def load_cases(path):
    rows = parse(path.read_text(encoding="utf-8-sig"))
    if not isinstance(rows, list) or not rows:
        raise ValueError("用例必须为非空数组")
    result = {}
    for row in rows:
        if not isinstance(row, dict) or not {"id", "input", "expected"} <= row.keys():
            raise ValueError("用例字段不完整")
        key = row["id"]
        if not isinstance(key, str) or not key.strip() or key in result:
            raise ValueError("用例编号无效或重复")
        result[key] = row["expected"]
    return result


def check(cases, path):
    outputs = parse(path.read_text(encoding="utf-8-sig"))
    if not isinstance(outputs, dict):
        raise ValueError("输出文件必须为对象")
    passed, failures = set(), {}
    for key, expected in cases.items():
        if key not in outputs:
            failures[key] = "缺少输出"
        elif not isinstance(outputs[key], str):
            failures[key] = "未提供原始字符串"
        else:
            try:
                if equal(parse(outputs[key]), expected):
                    passed.add(key)
                else:
                    failures[key] = "值或结构不符"
            except (ValueError, InvalidOperation, RecursionError):
                failures[key] = "无效 JSON"
    for key in sorted(outputs.keys() - cases.keys()):
        failures[key] = "额外用例"
    return passed, failures


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("cases", type=Path)
    cli.add_argument("outputs", nargs="+", type=Path)
    args = cli.parse_args()
    cases = load_cases(args.cases)
    baseline = None
    for path in args.outputs:
        passed, failures = check(cases, path)
        report = {"文件": path.name, "通过": len(passed), "总数": len(cases), "失败": failures}
        if baseline is None:
            baseline = passed
        else:
            report.update({"新增通过": sorted(passed - baseline), "退步": sorted(baseline - passed)})
        print(json.dumps(report, ensure_ascii=False))
    return int(bool(failures))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, RecursionError, InvalidOperation) as exc:
        print(f"输入错误：{exc}", file=sys.stderr)
        sys.exit(2)
