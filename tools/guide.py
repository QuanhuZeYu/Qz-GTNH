"""按已公开的组合标签和建筑师配套版本维护首页下载表。"""

import argparse
import json
import re

from bundle import (BUNDLE_TAG, GITHUB, ROOT, VERSION, asset_url, git_output,
                    validate_combination, validate_compatibility)

START = "<!-- qz:downloads -->"
END = "<!-- /qz:downloads -->"


def tagged_json(tag, object_id, path):
    code, content, _ = git_output("show", f"{object_id}:{path}")
    if code:
        raise ValueError(f"标签 {tag} 中缺少 {path}")
    return json.loads(content)


def read_bundle(tag):
    match = re.fullmatch(BUNDLE_TAG, tag)
    if not match:
        raise ValueError(f"组合标签格式无效：{tag}")
    target, revision, beta = match.groups()
    # 组合与兼容范围都取自同一附注标签，工作树可能已在准备下一版。
    code, reference, _ = git_output("rev-parse", "--verify", f"refs/tags/{tag}^{{tag}}")
    if code:
        raise ValueError(f"缺少有效的本地组合标签：{tag}")
    object_id = reference.strip()
    data = tagged_json(tag, object_id, f"combinations/{target}.json")
    validate_combination(data, target, tag=tag)
    versions = {a["project"]: a["version"] for a in data["artifacts"]}
    targets = None
    if beta:
        targets = validate_compatibility(tagged_json(tag, object_id, "compatibility.json"), target)
    return target, revision, versions, targets


def beta_table(bundle, versions, targets):
    stable = [version for version in targets if "-" not in version]
    previews = [version for version in targets if "-" in version]
    if not stable:
        raise ValueError("通用包的兼容清单缺少 GTNH 正式版")
    stable.sort(key=lambda version: tuple(map(int, version.split("."))))
    span = stable[0] if len(stable) == 1 else f"{stable[0]}–{stable[-1]}"
    filename = bundle.rsplit("/", 1)[-1]
    lines = [
        f"| 通用 Beta 整包 | [{filename}]({bundle}) |",
        "| --- | --- |",
        f"| GTNH 正式版 | {span} |",
    ]
    if previews:
        lines.append(f"| GTNH 预览版 | {'、'.join(previews)} |")

    def link(project, label, suffix=""):
        version = versions[project]
        return f"[{label} {version}{suffix}]({asset_url(project, version)})"

    lines.extend([
        f"| 单独下载 | {link('miner', '矿工')} · {link('architect', '建筑师')} |",
        f"| 建筑师选装 | {link('architect-gtnh', '工业扩展')} · {link('architect-building', '建筑扩展')} |",
        f"| 配套运行库 | {link('uilib', 'UILib', ' ZIP')} · {link('compat', 'Compat', ' JAR')} |",
    ])
    return "\n".join(lines)


def architect_row(entry):
    target, version, extension = entry["gtnh"], entry["version"], entry["extensions"]
    if not all(re.fullmatch(VERSION, value) for value in (target, version, extension)):
        raise ValueError("请指定建筑师、内容扩展和 GTNH 的精确版本")
    links = (f"[建筑师 {version}]({asset_url('architect', version)})"
             f" · [工业扩展 {extension}]({asset_url('architect-gtnh', extension)})"
             f" · [建筑扩展 {extension}]({asset_url('architect-building', extension)})")
    return target, links, entry


def downloads():
    catalog = json.loads((ROOT / "installations.json").read_text(encoding="utf-8"))
    sections = []
    rows = []
    for tag in catalog["bundles"]:
        target, revision, versions, targets = read_bundle(tag)
        bundle = f"{GITHUB}/Qz-GTNH/releases/download/{tag}/qz-{tag}.zip"
        if targets is not None:
            sections.append(beta_table(bundle, versions, targets))
            continue
        miner = f"{GITHUB}/Qz-Miner/releases/tag/{versions['miner']}"
        links = f"[矿工组合包 r{revision}]({bundle}) · [矿工 {versions['miner']}]({miner})"
        rows.append((target, links, versions))
    if sections:
        sections.append("### 早期组合")
    rows.append(architect_row(catalog["architect"]))
    lines = ["| GTNH | 模组下载 | UILib 完整包 · Forge 1.7.10 | Compat |", "| --- | --- | --- | --- |"]
    for target, links, versions in sorted(rows, key=lambda row: row[0]):
        uilib, compat = versions["uilib"], versions["compat"]
        lines.append(f"| {target} | {links} | [{uilib} ZIP]({asset_url('uilib', uilib)}) "
                     f"| [{compat} JAR]({asset_url('compat', compat)}) |")
    sections.append("\n".join(lines))
    return "\n\n".join(sections)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="仅检查下载表是否需要更新")
    args = parser.parse_args()
    page = ROOT / "README.md"
    original = page.read_text(encoding="utf-8")
    if original.count(START) != 1 or original.count(END) != 1 or original.index(START) >= original.index(END):
        parser.error("首页需要一对完整的下载表标记")
    before, _, rest = original.partition(START)
    _, _, after = rest.partition(END)
    updated = before + START + "\n\n" + downloads() + "\n\n" + END + after
    if updated != original:
        if args.check:
            parser.error("首页下载表待更新，请运行 python tools/guide.py")
        page.write_text(updated, encoding="utf-8", newline="\n")
        print("已更新首页下载表")
    else:
        print("首页下载表与已公开组合一致")


if __name__ == "__main__":
    try:
        main()
    except ValueError as error:
        raise SystemExit(str(error)) from error
