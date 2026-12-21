# Qz-GTNH · Qz 系列模组

给已安装 GTNH 的玩家。想连锁挖矿，直接下载[矿工组合包](#矿工组合包)。想保存蓝图、跨存档建造，按[建筑师安装说明](#建筑师)选主模组和扩展。

## 下载

看主菜单底部的 GTNH 版本。**只用矿工时，下载对应的组合包即可。** 安装建筑师时，下载主模组和同一行的 UILib、Compat，两个扩展按需选择。

下表只列已发布的文件。[本地通用包](specs/combinations.md#本地通用包)覆盖 GTNH 2.6.0 至 2.9.3 的正式版和[清单所列的预览版](compatibility.json)。切换这些版本时，各模组都能沿用同一份 JAR。

<!-- qz:downloads -->

| GTNH | 模组下载 | UILib 完整包 · Forge 1.7.10 | Compat |
| --- | --- | --- | --- |
| 2.9.0 | [矿工组合包 r2](https://github.com/QuanhuZeYu/Qz-GTNH/releases/download/gtnh-2.9.0-r2/qz-gtnh-2.9.0-r2.zip) · [矿工 5.5.1](https://github.com/QuanhuZeYu/Qz-Miner/releases/tag/5.5.1) | [5.0.0-beta5 ZIP](https://github.com/QuanhuZeYu/Qz-UILib/releases/download/5.0.0-beta5/qz-uilib-minecraft-5.0.0-beta5-1.7.10.zip) | [1.0.0-beta3 JAR](https://github.com/QuanhuZeYu/Qz-UILib-Compat/releases/download/1.0.0-beta3/qz_uilib_compat-1.0.0-beta3.jar) |
| 2.9.0 | [建筑师 0.1.0-beta3](https://github.com/QuanhuZeYu/Qz-Architect-Minecraft/releases/download/0.1.0-beta3/qz_architect-0.1.0-beta3.jar) · [工业扩展 0.1.0-beta2](https://github.com/QuanhuZeYu/Qz-Architect-GTNH/releases/download/0.1.0-beta2/qz_architect_gtnh-0.1.0-beta2.jar) · [建筑扩展 0.1.0-beta2](https://github.com/QuanhuZeYu/Qz-Architect-GTNH/releases/download/0.1.0-beta2/qz_architect_building-0.1.0-beta2.jar) | [5.0.0-beta7 ZIP](https://github.com/QuanhuZeYu/Qz-UILib/releases/download/5.0.0-beta7/qz-uilib-minecraft-5.0.0-beta7-1.7.10.zip) | [1.0.0-beta4 JAR](https://github.com/QuanhuZeYu/Qz-UILib-Compat/releases/download/1.0.0-beta4/qz_uilib_compat-1.0.0-beta4.jar) |
| 2.9.0-RC-2 | [矿工组合包 r2](https://github.com/QuanhuZeYu/Qz-GTNH/releases/download/gtnh-2.9.0-RC-2-r2/qz-gtnh-2.9.0-RC-2-r2.zip) · [矿工 5.5.0](https://github.com/QuanhuZeYu/Qz-Miner/releases/tag/5.5.0) | [5.0.0-beta4 ZIP](https://github.com/QuanhuZeYu/Qz-UILib/releases/download/5.0.0-beta4/qz-uilib-minecraft-5.0.0-beta4-1.7.10.zip) | [1.0.0-beta2 JAR](https://github.com/QuanhuZeYu/Qz-UILib-Compat/releases/download/1.0.0-beta2/qz_uilib_compat-1.0.0-beta2.jar) |

<!-- /qz:downloads -->

同时使用两个模组时，先装正式版矿工组合包，再按[建筑师一行](#下载)整套更新运行库。主模组与扩展分别按表中版本安装。

## 矿工组合包

[Qz-Miner](https://github.com/QuanhuZeYu/Qz-Miner) 可连锁采集相邻的同类方块。[组合包](#下载)已含矿工和配套运行库。

1. 关闭游戏，从启动器打开当前实例的游戏文件夹，找到 `mods`。部分启动器会把它放在 `.minecraft` 里。
2. 解压组合包。升级时先移出旧的 `qz_miner` 和 `qz_uilib` 开头的 JAR，保留配置文件。
3. 将解压后 `mods` 里的全部 JAR 复制到游戏的 `mods`。进存档拿起镐，按住 `~` 挖掘。可在「选项 → 控制 → Qz-Miner → 连锁按键」改键。

## 建筑师

[Qz Architect](https://github.com/QuanhuZeYu/Qz-Architect-Minecraft) 可以把建筑保存为 PNG 蓝图，在另一个存档投影、核对材料、分步建造。

1. 先按[下载表](#下载)安装[配套运行库](#uilib-怎么搭配)，保留一份 [UniMixins 0.3.1](https://github.com/LegacyModdingMC/UniMixins/releases/tag/0.3.1) 的 `+unimixins-all` 包。
2. 把建筑师主模组 JAR 放入 `mods`。主模组已内置建筑师核心。
3. [工业扩展](https://github.com/QuanhuZeYu/Qz-Architect-GTNH#工业设备)支持部分 GregTech、Ender IO 设备和管线，[建筑扩展](https://github.com/QuanhuZeYu/Qz-Architect-GTNH#建筑装饰)支持 Carpenter’s Blocks、LittleTiles 等模组的建材和异形构件。两者可以一起安装。升级时同步替换主模组与已装扩展，客户端和独立服务器保持相同组合。

第一次使用时，用捕获工具选两个角点保存蓝图，再用浏览工具放置投影。施工前请备份世界，创造复原会覆盖选区内的方块，包括空气。详见[工具合成与第一次建造](https://github.com/QuanhuZeYu/Qz-Architect-Minecraft#第一次使用)。

## UILib 怎么搭配

[UILib](https://github.com/QuanhuZeYu/Qz-UILib) 提供界面、字体和输入，[Compat](https://github.com/QuanhuZeYu/Qz-UILib-Compat) 适配 GTNH 的渲染环境。单独安装或更新时，选[下载表](#下载)同一行的两个文件。

关闭游戏，移出旧版 UILib、Core、字体适配库和 Compat。把 ZIP 内的 **全部 JAR** 和单独下载的 **Compat JAR** 放入 `mods`。多个模组共用一套，Core 和字体适配库即使文件名没变也要一起换。

<details>
<summary>怎么检查文件有没有装齐？</summary>

检查 `mods` 里的运行库。前三个来自 UILib ZIP，最后一个单独下载，将「版本」换成下载表中相应的版本号。

```text
qz_uilib-版本.jar
qz_uilib-core-java8.jar
qz_uilib-font-adapter-java8.jar
qz_uilib_compat-版本.jar
```

文件名中的 `java8` 指字节码版本，使用新版 Java 启动 GTNH 也要安装这两个文件。

### Core、Platform、Minecraft、Compat 分别是什么

| 名字 | 做什么 | 你安装时怎么处理 |
| --- | --- | --- |
| **Core** | 提供界面的基础功能 | 用完整 ZIP 里的 `qz_uilib-core-java8.jar`。 |
| **Platform** | 提供字体、绘制等功能 | 字体适配库随包提供，部分绘制代码已装进宿主。 |
| **Minecraft 宿主** | 把 UILib 接入游戏 | 用完整 ZIP 里的 `qz_uilib-版本.jar`，它还需要同包的 Core 和字体适配库。 |
| **Compat** | 让 UILib 配合 GTNH 里的其他模组工作 | 按上表另装 Compat。当前 GTNH 组合需要它。 |

Core、Platform、Minecraft 分别维护版本，完整 ZIP 按已验证的组合装配。**玩家下载表格中的 Minecraft 完整 ZIP，再加 Compat，就能拿齐当前 GTNH 组合需要的 UILib 文件。**

</details>

## 启动报错怎么办

| 日志里出现 | 先检查 |
| --- | --- |
| `FontTextService` | 从同一份 UILib ZIP 重新复制 Core。 |
| `NativeFontService` | 从同一份 UILib ZIP 重新复制字体适配库。 |
| `Lwjgl3GlApi` | 按上表补上或更新 Compat。 |
| `Quad.colorChannel` | 按[同一行](#下载)重新安装 UILib 完整包和 Compat，移出旧 Core。 |

仍然无法启动时，请[反馈问题](https://github.com/QuanhuZeYu/Qz-GTNH/issues/new)，写明 GTNH 版本，并附上启动器导出的完整日志。

已归档的字体项目 [Qz-FontRender](https://github.com/QuanhuZeYu/Qz-FontRender) 和 [Qz-UILibAddon-FontRender](https://github.com/QuanhuZeYu/Qz-UILibAddon-FontRender) 供旧版用户查阅。当前组合使用 UILib 完整包里的字体适配库。

[开发与打包说明](<specs/combinations.md>) · [许可证](<LICENSE>)
