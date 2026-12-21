"""从工作站冻结的安装清单读取同一组联调制品。"""

import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path


def checked_bytes(path, checksum):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != checksum:
        raise ValueError(f"联调制品或清单已变化：{path}")
    return data


def source_commit(record):
    revision = record["source"]["revision"]
    if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", revision):
        raise ValueError("联调构建缺少有效的 Git 提交")
    return revision


@dataclass(frozen=True)
class Installation:
    version: str
    source: dict
    directory: Path
    files: dict
    dependencies: set

    def jar(self, name, *, library=False):
        item = self.files.get(name)
        path = self.directory / name
        if not item or Path(item["source"]) != path or path.resolve() != path:
            raise ValueError(f"本次冻结清单缺少运行件或路径不符：{name}")
        if library and item["sha256"] not in self.dependencies:
            raise ValueError(f"运行库与联调依赖不一致：{name}")
        return checked_bytes(path, item["sha256"])


def read_installation(record, published, cache):
    project = record["id"]
    path = Path(record["manifest"])
    directory = path.parent.parent
    if (directory.parent != cache or not directory.name.startswith(record["key"][:12] + "-")
            or path != directory / "install/install-manifest.json" or path.resolve() != path):
        raise ValueError(f"须使用工作站冻结的安装清单：{project}")
    manifest = json.loads(checked_bytes(path, record["manifestHash"]))
    if (manifest["schemaVersion"] != 1 or manifest["host"] != "legacy"
            or manifest["version"] != record["version"]):
        raise ValueError(f"安装清单格式、宿主或版本不一致：{project}")
    dependencies = {item["sha256"] for item in manifest.get("dependencies", [])}
    if not dependencies <= published:
        raise ValueError(f"安装依赖不属于本组发布收据：{project}")
    files = {item["name"]: item for item in manifest["files"]}
    if len(files) != len(manifest["files"]):
        raise ValueError(f"安装清单内的运行件重名：{project}")
    # 不把工作树、Maven 或安装目录的绝对路径写进可分发清单。
    source = {"commit": source_commit(record), "dirty": bool(record["source"].get("dirty")),
              "buildKey": record["key"], "manifestSha256": record["manifestHash"]}
    return Installation(record["version"], source, path.parent, files, dependencies)


def read_receipts(owner, components, cache):
    directory = Path(owner["directory"])
    if directory.parent != cache or directory.resolve() != directory or set(owner["receipts"]) != set(components):
        raise ValueError(f"工作站发布目录或收据集合不符：{owner['id']}")
    published = set()
    for component in components:
        path = directory / (component + ".json")
        receipt = json.loads(checked_bytes(path, owner["receipts"][component]))
        if component == "platform" and receipt.get("builtWithCore", owner["receipts"]["core"]) != owner["receipts"]["core"]:
            raise ValueError("UILib Platform 与 Core 的发布收据不一致")
        if component == owner["id"]:
            if receipt["version"] != owner["version"] or source_commit(receipt) != source_commit(owner):
                raise ValueError(f"宿主与发布收据的版本或源码不一致：{component}")
        if not receipt["artifacts"]:
            raise ValueError(f"缺少发布制品：{component}")
        published.update(item["sha256"] for item in receipt["artifacts"])
    return published


def installations(paths):
    # 消费仓的 directory 指向上游共享 Maven 仓，安装件则冻结在各自构建目录。
    records = {}
    cache = paths[0].parent.parent / "dev"
    for path in paths:
        if not path.is_absolute() or path.parent != paths[0].parent:
            raise ValueError("请传入同一工作站的构建记录绝对路径")
        record = json.loads(path.read_bytes())
        if not re.fullmatch(r"[a-f0-9]{64}", record["key"]) or path.name != record["key"] + ".json":
            raise ValueError(f"构建记录与构建键不符：{path}")
        records[record["id"]] = record
    groups = [(("minecraft", "compat", "miner"), ("core", "platform", "minecraft")),
              (("architect-minecraft", "architect-gtnh"), ("architect", "architect-minecraft"))]
    required = {name for members, _ in groups for name in members}
    if set(records) != required or len(paths) != len(records):
        raise ValueError("请各提供一份构建记录：" + "、".join(sorted(required)))
    result = {}
    receipts = {}
    for members, components in groups:
        owner = records[members[0]]
        published = read_receipts(owner, components, cache)
        receipts.update(owner["receipts"])
        for project in members:
            record = records[project]
            if record["receipts"] != owner["receipts"] or record["directory"] != owner["directory"]:
                raise ValueError(f"{project} 与 {owner['id']} 未使用同一组上游制品")
            result[project] = read_installation(record, published, cache)
    return result, receipts
