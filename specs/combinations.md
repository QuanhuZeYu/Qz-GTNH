# GTNH 版本组合

Qz-GTNH 是 Qz 生态面向 GTNH 的统一安装入口，按 GTNH 版本提供 Qz 系列模组及其运行库。新增 Qz 模组归入相应版本组合，具体模组的用法分别说明；业务源码、版本和发布归各上游仓。

## 范围

- 通用 Beta 从上游公开 Release 取矿工、UILib、Compat、建筑师及工业和建筑扩展。所有[适配目标](../compatibility.json)共用同一套 Minecraft 1.7.10 运行件。
- 保留 GTNH `2.9.0-RC-2` 与 `2.9.0` 的原矿工组合，包含矿工、UILib 和 Compat。
- 采用 Python 3.12+ 标准库完成下载、校验与 ZIP 打包。
- 自有代码采用 MIT；上游及第三方许可随安装包保留。

## 职责

`combinations/<GTNH版本>.json` 固定目标版本、上游项目版本、下载地址及 SHA256。通用包指定 `channel: beta`，从同一提交的 `compatibility.json` 读取适配范围，打包时写入 `supportedGtnh`。修订号取自 Git 标签。UILib 运行件和许可取自 Forge 1.7.10 完整 ZIP。

`tools/bundle.py` 从 Git 派生构建版本并输出对应 ZIP。标签后的提交、未打标签和未提交修改使用开发版本；未提交修改带内容指纹。下载及缓存均核对 SHA256；清单字段、下载失败、摘要不符、归档路径越界或输出冲突使构建失败。ZIP 包含 `mods/`、带构建版本和源码提交的组合清单、逐文件摘要与安装说明，文件顺序和时间戳固定。

安装包仅补充选定 GTNH 实例。替换既有 Qz 模组及配套运行库，保留整合包的 Java 与 UniMixins 等运行依赖。客户端与服务端使用同一组合。

## 通用包

同一套文件适用于 2.6.0 至 2.9.3 的正式版，以及 2.7.0-beta-4、2.9.0-beta-1 至 beta-3、2.9.0-RC-1 和 RC-2。保留各整合包自带的 UniMixins 和渲染组件。

矿工按所在版本的掉落规则采集。建筑师对 GregTech 的还原范围随目标版本变化。2.6 至 2.8 支持已识别的普通方块，2.9.0-beta-1 起增加独立矿石，beta-3 起增加已适配的机器和管线。beta-3 至 RC-2 的 TecTech 末影流体盖板按整台设备保存频道，不能单独迁移。跨版本施工会跳过无法还原的部件并保留对应材料。

ME 输出总线与输出仓在 2.9.0-beta-3 和 2.9.0-RC-1 只支持 40 tick，RC-2 起可按蓝图还原。基础容量须与目标设备对应。

## 本地通用包

在 Qz 工作站运行 `qz dev gtnh`。已有联调记录时，也可在本仓直接打包，传入工作站 `build/qz/records/` 下五份 JSON 的绝对路径，顺序不限。

```text
python tools/bundle.py local --records <minecraft> <compat> <miner> <architect-minecraft> <architect-gtnh>
```

同组的消费者与宿主必须使用相同的发布收据。打包器校验冻结清单和运行件摘要，只选 UILib 宿主、Core、字体库、Compat、矿工、建筑师及工业和建筑扩展。输出写入 `build/local/`，含 ZIP、来源清单及 SHA256。换 GTNH 版本无需换包。开发包不接受发布标签。

## 发布

组合修订独立于各项目版本。原矿工组合使用 `gtnh-<GTNH版本>-r<修订>`，通用 Beta 使用 `gtnh-<GTNH版本>-r<修订>-beta<序号>`。标签须匹配清单渠道和目标版本。已发布标签及制品保持不变。

分支 CI 构建全部组合。发布工作流仅手动触发，输入目标、已有 annotated tag 及 `PUBLISH <tag>`。从标签提交重建，在草稿中核对 ZIP、组合清单和 SHA256 三份附件后再公开。Beta 标记为预发布，不设为 Latest。push、tag 与 Release 沿工作站授权边界执行。

发布说明面向玩家，用短句写适用版本、完整安装包下载链接和文件复制步骤；明确旧 Qz 文件的处理方法与包内 Jar 全部安装。构建日志保留在 Actions，实机记录独立维护。

## 维护命令

使用 Python 3.12+ 标准库。组合输入见[通用 Beta 清单](../combinations/2.9.3.json)、[原正式版清单](../combinations/2.9.0.json)与 [RC2 清单](../combinations/2.9.0-RC-2.json)。

```text
python tools/bundle.py check
python tools/bundle.py version --target 2.9.0
python tools/bundle.py verify-release --target 2.9.0
python tools/bundle.py build
python tools/bundle.py build --target 2.9.0-RC-2
```

安装包、组合清单和 SHA256 输出到 `build/dist/`，下载缓存放在 `build/cache/`。`python tools/bundle.py build --offline` 仅使用本地缓存，缺少制品或摘要不符时报告对应文件并停止。两种构建都会校验摘要及宿主、Core、字体适配与 Compat 的关键类。

发布时创建并推送对应修订的 annotated tag，再运行 Release 工作流，填写目标、标签及 `PUBLISH <tag>`。上游项目继续独立维护版本与发布。

## 首页下载表

确认附件公开后，更新[安装组合](../installations.json)，运行 `python tools/guide.py`。通用包的适配范围和六个下载入口均取自同一发布标签。早期组合的建筑师版本另行指定。用 `python tools/guide.py --check` 在本地核对首页，需检出对应标签。
