# ocr-pipeline

**OCR 数据采集与校验流水线** · 从屏幕读数到写入工作簿

已累计采集 949 局数据，产出 15 页报告（7 表 8 图）。

```
DPI-aware 滚动截图 → OCR（百度 bbox）→ 结构化解析 → 多轮重叠去重 → 落库
```

## 数据质量与验收

采集结果经过三道校验：

- **收益符号**：按界面颜色核对净收益的正负，红字表示亏损，黑字表示盈利。
- **读数一致性**：交叉比对多轮读数，按时间和净收益分组，各字段取多数票。
- **像素级判重**：比对图像像素，判断记录是否重复。

**落库验收**：先备份原表，再追加记录并重算每日汇总与地图对比。通过断言 `Σ 地图合计 == 主表行数` 核对地图汇总与主表记录数。

## 流水线脚本

`pipeline/` 收录了第 26 批定型的采集与校验脚本：

| 文件 | 阶段 | 说明 |
|---|---|---|
| `pipeline/01_scroll_capture.py` | 采集 | DPI-aware 滚动截图 + 百度 OCR（bbox）+ MD5 重复帧检测 |
| `pipeline/02_parse_rows.py` | 解析 | 按界面坐标分带，从 bbox 提取 时间 / 结果 / 净收益 / 击杀 / 地图 / 干员 / 标签 |
| `pipeline/03_merge_rows.py` | 合并 | 按（时间, 净收益）分组，字段取多数票 |
| `pipeline/04_build_rows.py` | 合并 | 时间修正 + 按净收益唯一归属 + 产出新增记录 |
| `pipeline/05_make_csv.py` | 输出 | 生成 CSV（日期 / 时间 / 结果 / 净收益 / 地图 / 队伍 / 备注 / 击杀） |
| `pipeline/06_verify_color.py` | 校验 | 收益颜色校验（红字=负 / 黑字=正） |
| `pipeline/07_verify_pixdup.py` | 校验 | 像素级同一性判重 |
| `pipeline/08_verify_coverage.py` | 校验 | 相邻轮次时间重叠断言 |
| `pipeline/09_append_workbook.py` | 落库 | 备份原表 → 追加记录 → 重算每日汇总 / 地图对比 → 双合计断言 |

## 环境配置与窗口标定

路径和目标窗口标题均可通过环境变量覆盖：

- **采集窗口与轮次**：`CAPTURE_WINDOW`（目标窗口标题）、`OCR_ROUNDS`。
- **截图与中间结果**：`OCR_CAP_DIR`（默认 `./capture`）。
- **OCR 与文件路径**：`BAIDU_OCR_CLI`、`OCR_CSV`、`OCR_WORKBOOK`、`OCR_BACKUP_DIR`。

> **更换应用或分辨率时需重新标定**：`02_parse_rows.py` 的坐标区间和 `01_scroll_capture.py` 的滚动步长均取决于目标窗口的实际布局。

## 技术栈

`Python` · `百度 OCR（bbox）` · `Pillow` · `openpyxl` · `pywin32`
