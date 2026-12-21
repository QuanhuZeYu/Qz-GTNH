"""按已公开的组合标签和建筑师配套版本维护首页下载表。"""

import argparse
import json
import re

from bundle import GITHUB, ROOT, VERSION, asset_url, git_output, validate_combination

START = "<!-- qz:downloads -->"
END = "<!-- /qz:downloads -->"


def bundle_row(tag):
    # 下载表只引用已经公开的包，当前工作树的清单可能正在准备下一版。
    match = re.fullmatch(rf"gtnh-({VERSION})-r([1-9][0-9]*)", tag)
    if not match or git_output("cat-file", "-t", "refs/tags/" + tag)[1].strip() != "tag":
        raise ValueError(f"缺少有效的本地组合标签：{tag}")
    target, revision = match.groups()
    code, content, _ = git_output("show", f"refs/tags/{tag}:combinations/{target}.json")
    if code:
        raise ValueError(f"标签 {tag} 中缺少 {target} 的组合清单")
    data = json.loads(content)
    validate_combination(data, target)
    if "revision" in data and data["revision"] != int(revision):
        raise ValueError(f"清单修订与标签不一致：{tag}")
    versions = {a["project"]: a["version"] for a in data["artifacts"]}
    bundle = f"{GITHUB}/Qz-GTNH/releases/download/{tag}/qz-{tag}.zip"
    miner = f"{GITHUB}/Qz-Miner/releases/tag/{versions['miner']}"
    links = f"[矿工组合包 r{revision}]({bundle}) · [矿工 {versions['miner']}]({miner})"
    return target, links, versions


def architect_row(entry):
    target, version, extension = entry["gtnh"], entry["version"], entry["extensions"]
    if not all(re.fullmatch(VERSION, value) for value in (target, version, extension)):
        raise ValueError("请指定建筑师、内容扩展和 GTNH 的精确版本")
    host = f"{GITHUB}/Qz-Architect-Minecraft/releases/download/{version}"
    extensions = f"{GITHUB}/Qz-Architect-GTNH/releases/download/{extension}"
    links = (f"[建筑师 {version}]({host}/qz_architect-{version}.jar)"
             f" · [工业扩展 {extension}]({extensions}/qz_architect_gtnh-{extension}.jar)"
             f" · [建筑扩展 {extension}]({extensions}/qz_architect_building-{extension}.jar)")
    return target, links, entry


def downloads():
    catalog = json.loads((ROOT / "installations.json").read_text(encoding="utf-8"))
    rows = [bundle_row(tag) for tag in catalog["bundles"]]
    rows.append(architect_row(catalog["architect"]))
    lines = ["| GTNH | 模组下载 | UILib 完整包 · Forge 1.7.10 | Compat |", "| --- | --- | --- | --- |"]
    for target, links, versions in sorted(rows, key=lambda row: row[0]):
        uilib, compat = versions["uilib"], versions["compat"]
        lines.append(f"| {target} | {links} | [{uilib} ZIP]({asset_url('uilib', uilib)}) "
                     f"| [{compat} JAR]({asset_url('compat', compat)}) |")
    return "\n".join(lines)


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
