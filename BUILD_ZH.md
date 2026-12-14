# 构建说明（简体中文）

随机皮肤管理器 v4.24 汉化版 — Windows x64 发布用源码

1. 在 Windows x64 上准备 **Python 3.10 及以上**（需带 Tk），建议装在短路径下。
2. 将源码解压到 `C:\RSMBuild` 这类较短的路径。准备兼容版本的 RapidOCR 与 ONNX Runtime；
   若使用 Python 3.10，请选用与 3.10 兼容的包版本。所需包名见 `requirements_ocr_release.txt`。
   构建脚本**不会**自动安装依赖，会直接使用当前环境中已安装的版本与 OCR 模型。
   已有构建环境请执行 `python -m pip install "watchdog>=4,<7"` 以加入 Mods 监视模块。
3. 运行 `build_windows.cmd`。脚本会先检查所需模型并以哈希方式打包；出错详情见构建控制台。
4. 产物：`dist\Random Skin Manager v4.23 Fast Apply RC12.44-Field-Test13 Windows x64.zip`
   （版本号沿用上游命名）。解压时 **EXE 与 `_internal` 文件夹必须放在一起**。
   EXE 属性 → 详细信息 → 版权会显示 `© 2026 abbb4 (MIT License)`。
5. 正式发布前请在一台干净的 Windows 上验证运行与实际应用，并确认皮肤包与模型的重分发条款。
   构建环境的包版本会记录在 EXE ZIP 内的 `build_versions.json`。

## 汉化版的额外说明

- 本分支只改动了**界面/提示文案与文档**，未改动打包结构、依赖列表与 OCR 模型。
- 构建产物默认仍读取 `%LOCALAPPDATA%\GIMI Random Skin Manager` 作为数据目录，与上游一致（便于沿用既有配置）。
- 如需中文 OCR，请自行替换 `ocr_backend.py` 中的 `Rec.lang_type` 并放入对应 ONNX 模型。
