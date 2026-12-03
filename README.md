# 需求目录

每个目录对应一条独立数据流或一个可评审的数据开发需求，建议使用三位编号和短主题命名：

```text
specs/002-customer-segmentation/
  spec.md
  clarifications.md
  plan.md
  tasks.md
```

推荐顺序是 `spec.md` → `clarifications.md` → `plan.md` → `tasks.md` → `examples/<feature>/` 四文件。变更业务口径时，先更新规范和澄清决策，再更新方案、任务和实现。
