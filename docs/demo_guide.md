# Demo 与展示指南

## 1. 展示前检查

在项目根目录执行：

```bash
python -m unittest discover -s tests -v
python scripts/serve_demo.py
```

确认终端显示 `CodeRuleGuard demo: http://127.0.0.1:8765`，再用浏览器打开该地址。页面顶部应显示 61 条规则、6 个仓库、0.977 的变异 F1 和 5.0% 的独立测试原始源码告警率。反向挖掘结果单独保存在 `results/bad_patterns.md`，适合在说明规则来源后展示。

演示 Qwen 候选修复时，先在启动 Demo 的同一个终端配置：

```bash
export QWEN_API_KEY='...'
export QWEN_BASE_URL='http://host:port/v1'
export QWEN_MODEL='qwen3-8b-sat'
export QWEN_CONTEXT_TOKENS='8192'
export QWEN_MAX_OUTPUT_TOKENS='1800'
export QWEN_MAX_CONTEXT_CHARS='7200'
python scripts/serve_demo.py --repair-provider both
```

页面第五项指标应显示 `qwen3-8b-sat + deterministic-ast`。每条告警下方会同时出现 Qwen、确定性 AST 和双路径比较按钮。密钥只由服务端读取，不进入浏览器响应或项目结果。

如果需要无模型演示，可使用确定性 AST 修复器启动 Demo：

```bash
python scripts/serve_demo.py --repair-provider deterministic
```

该路径直接生成并验证导入、装饰器、类型标注、基类、异步声明、显式导出和占位符调用等结构补丁。

## 2. 推荐演示流程

1. 说明输入是仓库、仓库内相对路径和 Python 源码，输出是带位置和训练源码证据的项目规则告警。
2. 点击 `Load a mined-rule violation`。页面按仓库轮换载入独立测试集自动生成的固定样例。
3. 点击 `Run code review`，展示规则编号、实体、行号、置信度和证据。
4. 根据 `mutation` 提示恢复被删除的类型标注、装饰器、基类、导入或调用，再次审查并确认目标告警解除。
5. 点击 `Compare both repairs`。页面把同一份目标实体分别交给 Qwen 和确定性 AST 修复器，两条候选独立执行语法、上下文、目标消除、新告警和改动规模检查，并排展示 diff。
6. 选择任一通过验证的结果，点击 `Apply this validated patch` 放回编辑框。再次点击 `Run code review`，确认目标告警已消失。规则检测和补丁验证本身是确定性的，两种候选提供方只负责提出代码。

Demo 共保存 26 个样例：FastAPI、Flask、HTTPX、Pydantic 和 Pytest 各 5 个，Requests 1 个。前端默认轮换选择 12 个，保证六个仓库均能展示。

## 3. 命令行差分演示

准备同一路径的修改前和修改后文件后执行：

```bash
python scripts/review_code.py \
  --repository requests \
  --path src/requests/api.py \
  --before /path/to/api_before.py \
  --file /path/to/api_after.py
```

不传 `--before` 时返回当前文件的全部适用告警；传入后只返回修改后新出现的告警。

## 4. 指标口径

- 0.977413 是平衡变异集上的 F1。35/61 条规则在独立测试集有正例，共生成 476 个违规样本；另外 26 条规则没有测试正例，未进入该指标。
- 4.9569% 是 1,856 个适用原始测试实体—规则对上的告警率。在把固定版本源码视为合规样本时，它是误报率估计。
- 8 个历史案例是实体—规则对，均表现为修改前告警、修改后解除。
- 31 个反向坏模式候选由 26 个缺失预期型和 5 个历史删除型组成；独立测试中 13 个候选复现，合计 88/1,844 个适用候选—实体对，复现率为 4.7722%。该指标描述候选在未参与挖掘文件中的再次出现情况。
- 历史删除型候选使用训练历史挖掘，在历史测试事件中匹配到 1 次删除、0 次新增；每项均保留提交证据，便于结合批量重构语境讲解。
- Qwen 固定修复评测使用 8192-token 总上下文、1800-token 输出预算和 7200 个源码字符，采用局部编辑协议后 7/7 个候选通过全部本地验证，验证通过率 1.000000；Pytest 长字符串样例通过最小锚点编辑完成修复。
- 文件按约 60%/25%/15% 划分；质量门槛要求至少 3 个验证适用实体、训练与验证置信度均至少 0.75、Wilson 95% 下界至少 0.4，随后合并双向规则并以 0.02 容差删除被支配规则。

## 5. 备用方案

若默认端口不可用，可执行：

```bash
python scripts/serve_demo.py --port 9000
```

若浏览器演示受限，可使用 `scripts/suggest_fixes.py` 展示建议和 diff，或展示 `results/qwen_repair_evaluation.json`、`results/rules.md`、`results/bad_patterns.md`、`results/bad_pattern_evaluation.json`、`results/summary.json`、`results/history_evaluation.json`。公开仓库源码无需放入提交包，复现时由 `scripts/fetch_data.py` 按固定 commit 获取。
