# 调查手册

## 通用扫描顺序

1. 先阅读 README 和项目文档。
2. 检查 package、build、lock、workspace 等构建文件。
3. 寻找源码根目录、测试、配置、路由、命令、任务、模型、迁移和 schema。
4. 将项目分类为 web app、backend API、CLI、worker、library、monorepo、mixed system 或 unknown。
5. 根据目录、路由分组、包、业务边界或测试选择模块边界。
6. 从入口点追踪业务流程，直到终态副作用。
7. 记录未知项，不要用猜测填空。

## 大仓库策略

当疑似模块超过八个、存在多个应用、或文件数超出快照预算时，先输出导航图，再分阶段推进：架构、高价值模块、业务流程、数据契约、运行验证、最终综合。

## 入口点线索

- Python: `pyproject.toml`, `setup.cfg`, `__main__.py`, `if __name__ == "__main__"`, FastAPI/Flask/Django 文件。
- JavaScript/TypeScript: `package.json`, framework routes, `src/main.*`, `app.*`, `server.*`, CLI bins。
- Java/Kotlin: Maven/Gradle 文件、Spring controllers、application classes。
- Go: `go.mod`, `cmd/`, `main.go`。

## 输出纪律

每个角色输出都必须包含 claim、evidence、confidence、reasoning 和 unknowns。
