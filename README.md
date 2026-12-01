# ashare_reg_lockup_abnormal_options_newyear_failureprove

**注册制 6 个月解禁后接、严重异动追涨、期权到期周回避、新年第一周、龙虎榜条件追涨：A股第七轮的 5 条，全部失败。** 属于 [A股量化失败合集 ashare-failure-archive](https://github.com/runningshark/ashare-failure-archive)。

| # | 编号 | 规则 | 结论 | 关键数字 | 档案 |
|---|---|---|---|---|---|
| 56 | G01 | 注册制 6 个月解禁后接：科创板、创业板注册制新股上市满 6 个月后第 5 个交易日收盘买，持有 20 个交易日 | 确认失败（为负） | 每笔超出随手进场 −0.29%（t = −0.41）；训练段 / 验证段 t nan / −0.41 | [详情](reports/G01_registration_ipo_6m_lockup_after.md) |
| 57 | G02 | 严重异动追涨：收盘价第一次涨到 10 个交易日前的 2 倍以上那天收盘买，持有 10 个交易日 | 确认失败（显著为负） | 每笔超出随手进场 −4.40%（t = −3.29）；训练段 / 验证段 t −0.51 / −3.34 | [详情](reports/G02_severe_abnormal_chase.md) |
| 58 | G03 | 期权到期周回避：2015 年上证50ETF 期权上市以后，一直持有沪深300，只在每月第四个星期三所在的那一周空仓 | 确认失败（不显著） | 择时超额 +0.53%/年（t = 0.30）；训练段 / 验证段 t 0.40 / 0.21；平移检验 p = 0.286 | [详情](reports/G03_options_expiry_week_avoid.md) |
| 59 | G04 | 新年第一周：只在每年前 5 个交易日持有沪深300 | 确认失败（为负） | 择时超额 −0.34%/年（t = −0.37）；训练段 / 验证段 t −0.58 / 0.21；平移检验 p = 0.617 | [详情](reports/G04_new_year_first_week.md) |
| 60 | G05 | 龙虎榜条件追涨：振幅 ≥ 15%、涨幅 ≥ 7% 但没封涨停，明天开盘买，后第 3 个交易日开盘卖 | 确认失败（显著为负） | 每笔超出随手进场 −1.07%（t = −6.49）；训练段 / 验证段 t −4.43 / −5.15 | [详情](reports/G05_lhb_condition_chase.md) |

- 总览：[FAILURE_REPORT.md](FAILURE_REPORT.md)；档案：[reports/](reports/)；登记和代码在 `r7/`（引擎沿用前几轮）
- 数据约 570 MB，不随仓库转发，`py verify.py` 第一次运行时自动下载固定版本并核对 SHA-256

```bash
git clone https://github.com/runningshark/ashare_reg_lockup_abnormal_options_newyear_failureprove
cd ashare_reg_lockup_abnormal_options_newyear_failureprove
pip install numpy pandas
py verify.py
```

不构成任何投资建议。
