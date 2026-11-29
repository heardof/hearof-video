# 贡献指南

欢迎贡献！hearof-video 是一个社区驱动的 Agent Skill。

## 怎么贡献

1. **提 Issue**：bugs、想法、新专家团建议
2. **改文档**：`references/*.md` 里的规则有问题就提 PR
3. **加专家团**：在 `config/theme.json` 加配置 + `references/` 加规范
4. **加闸门**：在 `scripts/` 加检查脚本，接入 `15-chief-inspector.py`
5. **修脚本**：Python 3.9+ 兼容，输出 UTF-8

## 开发原则

- **配置驱动**：所有可调项进 `config/theme.json`，不硬编码
- **通用优先**：不能出现机器特定的绝对路径
- **闸门卡死**：分镜写了 ≠ 代码实现了——任何"承诺-实现"都要有机器校验
- **音画同源**：配音是唯一主轴，禁止进度均分

## 测试

```bash
python -m py_compile scripts/*.py
python scripts/00-init.py "测试主题"   # 验证隔离
python scripts/15-chief-inspector.py all  # 验证闸门
```

## 提交 PR

描述清楚：改了什么、为什么、怎么验证。
