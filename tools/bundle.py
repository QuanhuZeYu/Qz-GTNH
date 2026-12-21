"""从公开组合或工作站联调记录生成 GTNH 补充安装包。"""

import argparse
import hashlib
import io
import json
import os
import re
import subprocess
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
GITHUB = "https://github.com/QuanhuZeYu"
REPOSITORIES = {"miner": "Qz-Miner", "uilib": "Qz-UILib", "compat": "Qz-UILib-Compat"}
VERSION = r"[0-9]+[.][0-9]+[.][0-9]+(?:-[A-Za-z0-9.-]+)?"
UILIB_LIBRARIES = ("qz_uilib-core-java8.jar", "qz_uilib-font-adapter-java8.jar")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def git_output(*arguments):
    # 版本和下载表都取本地 Git 事实，部分检出缺对象时也不隐式访问远端。
    result = subprocess.run(["git", *arguments], cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                            env={**os.environ, "GIT_NO_LAZY_FETCH": "1"})
    return result.returncode, result.stdout, result.stderr


def version_info(combination=None):
    code, top, _ = git_output("rev-parse", "--show-toplevel")
    if code != 0 or Path(top.strip()).resolve() != ROOT:
        raise ValueError("版本需要本仓完整 Git 检出，请先初始化仓库和标签")
    code, commit, error = git_output("rev-parse", "--verify", "HEAD^{commit}")
    if code != 0:
        raise ValueError("仓库尚无可构建提交：" + error.strip())
    commit = commit.strip()
    tag = None
    distance = None
    revision = 0
    if combination is None:
        version = f"gtnh-local-g{commit[:12]}"
    else:
        prefix = f"gtnh-{combination['gtnh']}-r"
        code, description, _ = git_output("describe", "--tags", "--long", "--abbrev=12", "--match", prefix + "[0-9]*")
        version = f"{prefix}0-dev-g{commit[:12]}"
        if code == 0:
            match = re.fullmatch(re.escape(prefix) + r"([1-9][0-9]*)-([0-9]+)-g([0-9a-f]+)", description.strip())
            if match is None:
                raise ValueError("组合标签格式无效：" + description.strip())
            revision = int(match[1])
            distance = int(match[2])
            tag = prefix + str(revision)
            version = tag if distance == 0 else f"{tag}-{distance}-g{match[3]}"
    code, status, error = git_output("status", "--porcelain=v1", "-z", "--untracked-files=normal")
    if code != 0:
        raise ValueError("无法读取 Git 工作区状态：" + error.strip())
    dirty = bool(status)
    if dirty:
        digest = hashlib.sha256()

        def field(value):
            digest.update(len(value).to_bytes(8, "big"))
            digest.update(value)

        field(status.encode("utf-8"))
        code, difference, _ = git_output("diff", "--binary", "--no-ext-diff", "--no-textconv", "--no-color", "HEAD", "--")
        other_code, untracked, _ = git_output("ls-files", "--others", "--exclude-standard", "-z")
        if code != 0 or other_code != 0:
            raise ValueError("无法读取开发版本对应的源码差异")
        field(difference.encode("utf-8"))
        for name in sorted(filter(None, untracked.split(chr(0)))):
            field(name.encode("utf-8"))
            source = ROOT / name
            if source.is_symlink():
                field(b"symlink")
                field(hashlib.sha256(os.readlink(source).encode("utf-8")).digest())
            elif source.is_file():
                field(b"file")
                field(hashlib.sha256(source.read_bytes()).digest())
            else:
                raise ValueError("生成开发版本时源码已变化，请重新运行：" + name)
        version += "-dirty." + digest.hexdigest()[:12]
    annotated = tag is not None and git_output("cat-file", "-t", "refs/tags/" + tag)[1].strip() == "tag"
    return {"version": version, "tag": tag, "revision": commit, "bundleRevision": revision, "dirty": dirty, "distance": distance, "annotated": annotated}


def verify_release(info, expected=None):
    if info["tag"] is None or info["distance"] != 0 or info["dirty"] or not info["annotated"]:
        raise ValueError("正式发布需要干净工作区的精确 annotated 组合标签；当前版本：" + info["version"])
    if expected and info["tag"] != expected:
        raise ValueError("发布输入与构建标签不一致：" + expected + " / " + info["tag"])


def asset_name(project, version):
    return {
        "miner": f"qz_miner-{version}.jar",
        "uilib": f"qz-uilib-minecraft-{version}-1.7.10.zip",
        "compat": f"qz_uilib_compat-{version}.jar",
    }[project]


def asset_url(project, version):
    if not re.fullmatch(VERSION, version):
        raise ValueError(f"项目须固定精确版本：{project}")
    return f"{GITHUB}/{REPOSITORIES[project]}/releases/download/{version}/{asset_name(project, version)}"


def validate_combination(data, target):
    if data["schemaVersion"] != 1 or data["minecraft"] != "1.7.10":
        raise ValueError(f"不支持的组合格式：{target}")
    if not re.fullmatch(VERSION, target) or target != data["gtnh"]:
        raise ValueError(f"GTNH 版本与文件名不一致：{target}.json")
    artifacts = data["artifacts"]
    if len(artifacts) != len(REPOSITORIES) or {a["project"] for a in artifacts} != set(REPOSITORIES):
        raise ValueError("组合须各包含一份 Miner、UILib、Compat")
    for artifact in artifacts:
        project, version = artifact["project"], artifact["version"]
        expected = asset_url(project, version)
        if artifact["url"] != expected or artifact["format"] != ("zip" if project == "uilib" else "jar"):
            raise ValueError(f"项目版本、来源或制品格式不一致：{project}")
        if not re.fullmatch(r"[a-f0-9]{64}", artifact["sha256"]):
            raise ValueError(f"SHA256 格式错误：{project}")


def load_combination(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    validate_combination(data, path.stem)
    if "revision" in data:
        raise ValueError("组合修订由 Git 标签决定，请移除源清单中的 revision")
    info = version_info(data)
    data["revision"] = info["bundleRevision"]
    data["version"] = info["version"]
    data["source"] = {"commit": info["revision"], "tag": info["tag"], "dirty": info["dirty"]}
    return data


def download(artifact, *, offline):
    cache = ROOT / "build/cache" / (artifact["sha256"] + "." + artifact["format"])
    cached = cache.is_file()
    if cached:
        content = cache.read_bytes()
    else:
        if offline:
            name = asset_name(artifact["project"], artifact["version"])
            raise ValueError(f"离线构建缺少 {name}，请先联网构建以填充 {cache}")
        request = urllib.request.Request(artifact["url"], headers={"User-Agent": "Qz-GTNH"})
        with urllib.request.urlopen(request, timeout=60) as response:
            content = response.read()
    if sha256(content) != artifact["sha256"]:
        source = cache if cached else artifact["url"]
        raise ValueError(f"制品 SHA256 不符：{source}")
    if not cached:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_bytes(content)
    return content


def add_file(files, name, content):
    path = PurePosixPath(name)
    if not name or "\\" in name or ":" in name or path.is_absolute() or any(part in ("", ".", "..") for part in name.split("/")):
        raise ValueError(f"归档路径无效：{name}")
    # Windows 实例也须保持路径唯一，避免大小写覆盖。
    if name.casefold() in {key.casefold() for key in files}:
        raise ValueError(f"组合文件冲突：{name}")
    files[name] = content


def install_files(combination, *, offline):
    files = {}
    for artifact in combination["artifacts"]:
        content = download(artifact, offline=offline)
        if artifact["format"] == "jar":
            add_file(files, "mods/" + asset_name(artifact["project"], artifact["version"]), content)
            continue
        # 复用上游完整安装包；显式约束运行 Jar，许可和其他随包文本一并保留。
        expected_jars = {f"qz_uilib-{artifact['version']}.jar", *UILIB_LIBRARIES}
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            entries = [entry for entry in archive.infolist() if not entry.is_dir()]
            actual_jars = {entry.filename for entry in entries if entry.filename.lower().endswith(".jar")}
            if actual_jars != expected_jars:
                raise ValueError(f"UILib 必需运行 Jar 不符：{sorted(actual_jars)}")
            for entry in entries:
                destination = ("mods/" if entry.filename in expected_jars else "upstream/uilib/") + entry.filename
                add_file(files, destination, archive.read(entry))
    return files


def verify_runtime(files, combination):
    versions = {a["project"]: a["version"] for a in combination["artifacts"]}
    compat = asset_name("compat", versions["compat"])
    # Qz-Miner#259：主 Mod 齐全仍可能缺 Core，LWJGL3 binding 则由 Compat 提供。
    required = {
        f"qz_uilib-{versions['uilib']}.jar": "club/heiqi/uilib/UILib.class",
        "qz_uilib-core-java8.jar": "club/heiqi/uilib/ui/scene/text/font/FontTextService.class",
        "qz_uilib-font-adapter-java8.jar": "club/heiqi/uilib/host/font/freetype/NativeFontService.class",
        compat: "club/heiqi/uilib/host/client/gl/Lwjgl3GlApi.class",
    }
    jars = {path.removeprefix("mods/"): data for path, data in files.items() if path.startswith("mods/")}
    missing = required.keys() - jars.keys()
    if missing:
        raise ValueError("缺少运行件：" + "、".join(sorted(missing)))
    for name, data in jars.items():
        with zipfile.ZipFile(io.BytesIO(data)) as jar:
            if jar.testzip() is not None:
                raise ValueError(f"运行 Jar 内容损坏：{name}")
            class_name = required.get(name)
            if class_name and class_name not in jar.namelist():
                raise ValueError(f"运行依赖缺失：{name} 须包含 {class_name}")
            # Compat 与独立库没有 mcmod.info，已按收据、文件名及所需服务类核对。
            if combination.get("channel") == "local" and name not in (compat, *UILIB_LIBRARIES):
                entries = json.loads(jar.read("mcmod.info"))["modList"]
                if not any(f"{item['modid']}-{item['version']}.jar" == name for item in entries):
                    raise ValueError(f"运行 Jar 的模组 ID 或版本与安装清单不一致：{name}")


def local_combination(paths):
    from workspace import installations

    targets = json.loads((ROOT / "compatibility.json").read_text(encoding="utf-8"))
    versions = targets["gtnh"]
    if (targets["minecraft"] != "1.7.10" or not isinstance(versions, list) or not versions
            or not all(re.fullmatch(VERSION, v) for v in versions) or len(versions) != len(set(versions))):
        raise ValueError("请在 compatibility.json 指定不重复的 GTNH 完整版本号")
    records, receipts = installations(paths)
    mods = {
        "minecraft": ("qz_uilib",),
        "compat": ("qz_uilib_compat",),
        "miner": ("qz_miner",),
        "architect-minecraft": ("qz_architect",),
        "architect-gtnh": ("qz_architect_gtnh", "qz_architect_building"),
    }
    files = {}
    artifacts = []
    for project, ids in mods.items():
        record = records[project]
        if not re.fullmatch(VERSION, record.version):
            raise ValueError(f"无效的联调版本：{project}")
        names = [f"{mod}-{record.version}.jar" for mod in ids]
        if project == "minecraft":
            # 宿主联调清单还有验证模组及其媒体库，玩家只需同包的 Core 与字体库。
            names.extend(UILIB_LIBRARIES)
        members = []
        for name in names:
            content = record.jar(name, library=name in UILIB_LIBRARIES)
            add_file(files, "mods/" + name, content)
            members.append({"name": name, "sha256": record.files[name]["sha256"]})
        artifacts.append({"project": "uilib" if project == "minecraft" else project,
                          "version": record.version, "source": record.source, "files": members})
    info = version_info()
    fingerprint = sha256(json.dumps(artifacts, sort_keys=True).encode("utf-8"))[:12]
    combination = {
        "schemaVersion": 1, "channel": "local", "minecraft": targets["minecraft"], "gtnh": versions,
        "version": info["version"] + "-" + fingerprint,
        "source": {"commit": info["revision"], "dirty": info["dirty"]},
        "receipts": receipts, "artifacts": artifacts,
    }
    return combination, files


def build(combination, *, offline):
    files = install_files(combination, offline=offline)
    instructions = (
        f"Qz-GTNH / GTNH {combination["gtnh"]} / {combination["version"]}\n\n"
        "备份对应 GTNH 实例，移除旧 Qz-Miner、UILib、Compat 和旧拆分运行件，保留原配置。\n"
        "将本包内容合并到实例的 .minecraft 目录；mods 内的全部 Jar 一起安装，upstream 保留上游说明。\n"
    )
    write_bundle(combination, files, ROOT / "build/dist", instructions)


def build_local(paths):
    combination, files = local_combination(paths)
    instructions = (
        f"Qz-GTNH 本地开发包 / {combination['version']}\n"
        f"适配目标：GTNH {'、'.join(combination['gtnh'])}，共用一套文件。\n\n"
        "关闭游戏和服务端，移出旧版矿工、建筑师及扩展、UILib、Compat 与旧拆分运行件，保留配置。\n"
        "把本包 mods 内的全部 JAR 放入实例的 mods 目录。\n"
        "建筑师支持已识别的 GregTech 普通方块。独立矿石从 2.9.0-beta-1 起支持，机器和管线从 beta-3 起支持。\n"
        "2.9.0-beta-3 至 RC-2 的 TecTech 末影流体盖板无法单独迁移频道。\n\n"
    )
    write_bundle(combination, files, ROOT / "build/local", instructions)


def write_bundle(combination, files, output, instructions):
    verify_runtime(files, combination)
    manifest = (json.dumps(combination, ensure_ascii=False, indent=2) + chr(10)).encode("utf-8")
    add_file(files, "combination.json", manifest)
    add_file(files, "LICENSE", (ROOT / "LICENSE").read_bytes())
    instructions += (
        "必需运行文件（含独立 Core 与字体适配库）：\n"
        + "".join(f"- {name}\n" for name in sorted(files) if name.startswith("mods/"))
        + "\n"
        "沿用目标 GTNH 整合包的 Java、UniMixins 与其他原有依赖，客户端与服务端使用同一组合。\n"
        "文件摘要见 files.sha256，来源与精确版本见 combination.json。\n"
    )
    add_file(files, "INSTALL.txt", instructions.encode("utf-8"))
    checksums = "".join(f"{sha256(files[name])}  {name}\n" for name in sorted(files))
    add_file(files, "files.sha256", checksums.encode("utf-8"))
    output.mkdir(parents=True, exist_ok=True)
    basename = combination["version"].replace("gtnh-", "qz-gtnh-", 1)
    result = output / (basename + ".zip")
    # 固定顺序、权限与时间戳，使同一运行环境的重复构建字节一致。
    with zipfile.ZipFile(result, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in sorted(files):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, files[name], compresslevel=9)
    lock = output / (basename + ".json")
    lock.write_bytes(manifest)
    summary = "".join(f"{sha256(p.read_bytes())}  {p.name}\n" for p in (result, lock))
    (output / (basename + ".sha256")).write_text(summary, encoding="utf-8", newline="\n")
    print(f"构建完成：{result.name}；运行 Jar：{sum(name.startswith("mods/") for name in files)}；SHA256：{sha256(result.read_bytes())}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("check", "build", "version", "verify-release", "local"))
    parser.add_argument("--target", default="all", help="GTNH 版本，默认 all")
    parser.add_argument("--expect-tag", help="发布时核对精确 annotated 标签")
    parser.add_argument("--offline", action="store_true", help="只从本地缓存读取并校验制品")
    parser.add_argument("--records", type=Path, nargs=5, help="本地通用包的五份工作站联调记录绝对路径")
    args = parser.parse_args()
    if args.command == "local":
        if not args.records or args.expect_tag is not None or args.target != "all":
            parser.error("本地通用包需要 --records，不指定单个 GTNH 版本或发布标签")
        build_local(args.records)
        return
    if args.records:
        parser.error("只有 local 命令可以读取工作站联调记录")
    paths = sorted((ROOT / "combinations").glob("*.json"))
    selected = [p for p in paths if args.target == "all" or p.stem == args.target]
    if not selected or ((args.expect_tag or args.command == "verify-release") and len(selected) != 1):
        parser.error("请选择有效目标；发布标签校验须选择单个目标")
    for path in selected:
        combination = load_combination(path)
        if args.expect_tag or args.command == "verify-release":
            verify_release(version_info(combination), args.expect_tag)
        if args.command == "version":
            print("QZ_VERSION=" + combination["version"])
            print("QZ_VERSION_INFO=" + json.dumps(version_info(combination), ensure_ascii=False))
        else:
            print(f"清单有效：{combination['version']}")
        if args.command == "build":
            build(combination, offline=args.offline)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, zipfile.BadZipFile) as error:
        raise SystemExit(str(error)) from error
