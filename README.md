# Qz-GTNH · Qz 系列模组

给已安装 GTNH 的玩家。想连锁挖矿，直接下载[矿工组合包](#矿工组合包)。想保存蓝图、跨存档建造，按[建筑师安装说明](#建筑师)选主模组和扩展。

## 已发布的模组

| 模组 | 能做什么 | 在哪里下载 |
| --- | --- | --- |
| [Qz-Miner · 矿工](https://github.com/QuanhuZeYu/Qz-Miner) | 按住 `~` 挖掘，连锁采集相邻的同类方块 | [组合包](#矿工组合包)已含矿工和配套运行库 |
| [Qz Architect · 建筑师](https://github.com/QuanhuZeYu/Qz-Architect-Minecraft) | 把建筑保存为 PNG 蓝图，在另一个存档投影、核对材料、分步建造 | [主模组与前置](#建筑师) |
| [建筑师 · 工业扩展](https://github.com/QuanhuZeYu/Qz-Architect-GTNH#工业设备) | 让蓝图识别 GregTech、Ender IO 等模组的部分设备和管线 | [工业扩展 JAR](https://github.com/QuanhuZeYu/Qz-Architect-GTNH/releases/download/0.1.0-beta1/qz_architect_gtnh-0.1.0-beta1.jar) |
| [建筑师 · 建筑扩展](https://github.com/QuanhuZeYu/Qz-Architect-GTNH#建筑装饰) | 捕获和还原 Carpenter’s Blocks、LittleTiles 等模组的建材和异形构件 | [建筑扩展 JAR](https://github.com/QuanhuZeYu/Qz-Architect-GTNH/releases/download/0.1.0-beta1/qz_architect_building-0.1.0-beta1.jar) |
| [Qz-UILib](https://github.com/QuanhuZeYu/Qz-UILib) 与 [Compat](https://github.com/QuanhuZeYu/Qz-UILib-Compat) | 为模组提供界面、字体和输入支持，适配 GTNH 的渲染环境 | [按版本配套下载](#uilib-怎么搭配) |

## 矿工组合包

看主菜单底部的 GTNH 版本，选择对应的 ZIP。当前 r2 包含矿工、UILib 和 Compat。**建筑师和两个扩展需要另装。**

| GTNH 版本 | 下载 | 包内矿工版本 |
| --- | --- | --- |
| 2.9.0 正式版 | [下载正式版组合包](https://github.com/QuanhuZeYu/Qz-GTNH/releases/download/gtnh-2.9.0-r2/qz-gtnh-2.9.0-r2.zip) | [5.5.1](https://github.com/QuanhuZeYu/Qz-Miner/releases/tag/5.5.1) |
| 2.9.0-RC-2 测试版 | [下载 RC2 组合包](https://github.com/QuanhuZeYu/Qz-GTNH/releases/download/gtnh-2.9.0-RC-2-r2/qz-gtnh-2.9.0-RC-2-r2.zip) | [5.5.0](https://github.com/QuanhuZeYu/Qz-Miner/releases/tag/5.5.0) |

1. 关闭游戏，从启动器打开当前实例的游戏文件夹，找到 `mods`。部分启动器会把它放在 `.minecraft` 里。
2. 解压组合包。升级时先移出旧的 `qz_miner` 和 `qz_uilib` 开头的 JAR，保留配置文件。
3. 将解压后 `mods` 里的全部 JAR 复制到游戏的 `mods`。进存档拿起镐，按住 `~` 挖掘。可在「选项 → 控制 → Qz-Miner → 连锁按键」改键。

## 建筑师

**GTNH 2.9.0 正式版 · [0.1.0-beta1](https://github.com/QuanhuZeYu/Qz-Architect-Minecraft/releases/tag/0.1.0-beta1)**

1. 按[版本表中「建筑师」一行](#uilib-怎么搭配)安装 UILib 和 Compat。已装正式版 r2 的玩家需要整套更新运行库，之后请勿再用 r2 覆盖。
2. 下载[建筑师主模组 JAR](https://github.com/QuanhuZeYu/Qz-Architect-Minecraft/releases/download/0.1.0-beta1/qz_architect-0.1.0-beta1.jar)，放入 `mods`。主模组已内置建筑师核心。保留一份 [UniMixins 0.3.1](https://github.com/LegacyModdingMC/UniMixins/releases/tag/0.3.1) 的 `+unimixins-all` 包。
3. 按蓝图需要选装[工业扩展和建筑扩展](https://github.com/QuanhuZeYu/Qz-Architect-GTNH/releases/tag/0.1.0-beta1)，可以同时安装。客户端与独立服务器保持相同版本和扩展组合。

第一次使用时，用捕获工具选两个角点保存蓝图，再用浏览工具放置投影。施工前请备份世界，创造复原会覆盖选区内的方块，包括空气。详见[工具合成与第一次建造](https://github.com/QuanhuZeYu/Qz-Architect-Minecraft#第一次使用)。

## UILib 怎么搭配

矿工组合包已带对应运行库。单独安装或更新时，请选同一行的两个文件。

| 使用场景 | UILib 完整包 · Forge 1.7.10 | Compat |
| --- | --- | --- |
| 2.9.0 正式版 · 建筑师 | [5.0.0-beta6 ZIP](https://github.com/QuanhuZeYu/Qz-UILib/releases/download/5.0.0-beta6/qz-uilib-minecraft-5.0.0-beta6-1.7.10.zip) | [1.0.0-beta4 JAR](https://github.com/QuanhuZeYu/Qz-UILib-Compat/releases/download/1.0.0-beta4/qz_uilib_compat-1.0.0-beta4.jar) |
| 2.9.0 正式版 · 矿工组合包 r2 | [5.0.0-beta5 ZIP](https://github.com/QuanhuZeYu/Qz-UILib/releases/download/5.0.0-beta5/qz-uilib-minecraft-5.0.0-beta5-1.7.10.zip) | [1.0.0-beta3 JAR](https://github.com/QuanhuZeYu/Qz-UILib-Compat/releases/download/1.0.0-beta3/qz_uilib_compat-1.0.0-beta3.jar) |
| 2.9.0-RC-2 · 矿工组合包 r2 | [5.0.0-beta4 ZIP](https://github.com/QuanhuZeYu/Qz-UILib/releases/download/5.0.0-beta4/qz-uilib-minecraft-5.0.0-beta4-1.7.10.zip) | [1.0.0-beta2 JAR](https://github.com/QuanhuZeYu/Qz-UILib-Compat/releases/download/1.0.0-beta2/qz_uilib_compat-1.0.0-beta2.jar) |

关闭游戏，移出旧版 UILib、Core、字体适配库和 Compat。把 ZIP 内的 **全部 JAR** 和单独下载的 **Compat JAR** 放入 `mods`。多个模组共用一套，Core 和字体适配库即使文件名没变也要一起换。

<details>
<summary>怎么检查文件有没有装齐？</summary>

以建筑师为例，`mods` 里应有以下运行库。前三个来自 UILib ZIP，最后一个单独下载。

```text
qz_uilib-5.0.0-beta6.jar
qz_uilib-core-java8.jar
qz_uilib-font-adapter-java8.jar
qz_uilib_compat-1.0.0-beta4.jar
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

仍然无法启动时，请[反馈问题](https://github.com/QuanhuZeYu/Qz-GTNH/issues/new)，写明 GTNH 版本，并附上启动器导出的完整日志。

已归档的字体项目 [Qz-FontRender](https://github.com/QuanhuZeYu/Qz-FontRender) 和 [Qz-UILibAddon-FontRender](https://github.com/QuanhuZeYu/Qz-UILibAddon-FontRender) 供旧版用户查阅。当前组合使用 UILib 完整包里的字体适配库。

[开发与打包说明](<specs/combinations.md>) · [许可证](<LICENSE>)
