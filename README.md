# 组织内部沟通网络中的部门边界与跨部门桥接

跨部门联系占全部通信关系的 **65.32%**，为什么仍能观察到明显的部门边界？

本研究使用 [Stanford SNAP 的 Email-Eu-core 数据集](https://snap.stanford.edu/data/email-Eu-core.html)，分析欧洲某研究机构 1,005 名成员、42 个部门之间的邮件联系。研究从三个层面展开，分别考察成员选择联系对象时的部门倾向、通信社区与正式部门的重合程度，以及个人在不同群体之间的桥接位置。

[数据说明](data/README.md) · [实验配置](config/experiment.json) · [结果表](results/tables) · [全部图表](results/figures)

## 主要发现

### 部门内的潜在联系更容易形成

同部门成员组成的有序对中，18.36% 有通信记录，跨部门成员对中只有 1.69%。跨部门的潜在组合更多，因此跨部门边在实际网络中仍占多数。

固定网络和各部门人数，随机重排部门标签 9,999 次。实际部门内边占比为 34.68%，是随机均值 4.67% 的 **7.42 倍**。没有一次置换达到观测值，采用加一校正后的单侧经验 p 值为 0.0001。[查看置换结果](results/tables/boundary.json)

### 多个部门可以共享一个通信社区

默认分辨率下，Louvain 算法在 10 个随机种子下得到 7 至 8 个社区，平均标准化互信息（NMI）为 0.571，平均调整兰德指数（ARI）为 0.296。以种子 42 为例，部门 0 和部门 7 各有 49 名非孤立成员，其中分别有 46 人和 48 人进入社区 3。

| 各部门成员的社区分布 | 分辨率对划分一致性的影响 |
| --- | --- |
| ![行表示部门，列表示社区，颜色表示部门内成员占比](results/figures/composition.png) | ![六档分辨率下 NMI 和 ARI 的均值与范围](results/figures/sensitivity.png) |

[社区构成](results/tables/composition.csv) · [全部 60 次运行](results/tables/runs.csv)

### 跨部门联系与最短路径位置有何不同？

在每个至少有 3 人且指标存在差异的度数组内，分别选取指标最高和最低的成员，再对 79 组等权求均值。每一组中的两名成员拥有相同数量的直接联系人。

| 组内选取条件 | 跨部门联系人占比 | 跨社区联系人占比 | 平均覆盖外部门数 |
| --- | ---: | ---: | ---: |
| 高介数 | 57.49% | 38.63% | 10.84 |
| 低介数 | 56.45% | 28.42% | 11.03 |
| 低结构约束度 | 77.44% | 51.14% | 14.80 |
| 高结构约束度 | 36.31% | 21.96% | 7.76 |

高、低介数组的跨部门联系人占比仅相差约 1 个百分点，跨社区占比却相差约 10 个百分点。低约束组接触的外部门更多。这些差异来自组内极值比较，尚未控制所在部门规模，不能据此推断因果关系或个人职责。

[配对记录](results/tables/pairs.csv) · [指标相关矩阵](results/figures/corr.png) · [前 20 名重合人数](results/tables/overlap20.csv)

## 复现实验

使用 Python 3.12，已在 Python 3.12.7 上测试。绘制中文图表需要微软雅黑或 Noto Sans CJK SC。

```bash
git clone https://github.com/gabriellaXL/email-eu-core-brokerage.git
cd email-eu-core-brokerage
python -m venv .venv
```

在 Windows PowerShell 中运行 `.\.venv\Scripts\Activate.ps1`，在 Linux 或 macOS 中运行 `source .venv/bin/activate`。激活环境后执行以下命令。

```bash
python -m pip install -r requirements.txt
python experiments/run_all.py
python experiments/verify.py
```

首次运行会从 SNAP 下载两个压缩文件至 `data/`。离线环境可按[数据说明](data/README.md)提前放置文件。运行脚本会覆盖同名结果。验证脚本针对仓库默认配置，修改参数后应另存结果并调整断言。

## 分析口径

- [网络构建](src/base.py) 从 25,571 条记录中移除 642 条自环，保留 24,929 条有向边。仅在最大无向连通分量的 986 人之间计算平均路径长度。
- [同质性检验](src/homophily.py) 保留发送方向，计算部门混合矩阵、同配系数和随机标签基准。
- [社区发现](src/community.py) 将任一方向的联系合并为一条无权边，在最大连通分量上测试 6 档分辨率，每档使用种子 42 至 51。
- [节点指标](src/brokers.py) 在有向图上计算 PageRank，在无向图上计算结构约束度和有效规模，并比较两种方向口径下的介数。
- [排名比较](src/compare.py) 排除 19 个孤立点，比较 Spearman 秩相关和前 10、20、50 名的交集。[邻域分析](src/ego.py) 按部门汇总关键节点的直接联系人。

一条有向边表示至少发生过一次邮件发送。数据无法确定通信频率、邮件内容或信息实际经过的路径。所有编号均为匿名标识。

## 许可与引用

项目代码采用 [MIT 许可证](LICENSE)。原始数据由 Stanford SNAP 提供，未随仓库分发。使用数据时请遵循[数据页面](https://snap.stanford.edu/data/email-Eu-core.html)的引用说明。
