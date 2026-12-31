# ocr-pipeline

**OCR 数据采集与校验流水线** · 从屏幕读数到落库

```
DPI-aware 滚动截图 → OCR（百度 bbox）→ 结构化解析 → 多轮重叠去重 → 落库
```

## 特性

- 累计采集 949 局数据
- 三道质量校验：
  - 收益颜色校验（红亏黑赚）
  - 多轮读数交叉比对
  - 像素级同一性判重
- 断言验收：`Σ 地图合计 == 主表行数`
- 产出 15 页报告（7 表 8 图）

## 代码

`pipeline/` 为第 26 批定型的采集 / 校验脚本（路径、窗口标题均可用环境变量覆盖）：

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

环境变量：`CAPTURE_WINDOW`（目标窗口标题）、`OCR_CAP_DIR`（截图 / 中间结果目录，默认 `./capture`）、`BAIDU_OCR_CLI`、`OCR_ROUNDS`、`OCR_CSV`、`OCR_WORKBOOK`、`OCR_BACKUP_DIR`。

> 说明：`02_parse_rows.py` 的坐标区间、`01_scroll_capture.py` 的滚动步长按目标窗口的实际布局标定，换应用或分辨率需重调。

## 技术栈

`Python` · `百度 OCR（bbox）` · `Pillow` · `openpyxl` · `pywin32`
