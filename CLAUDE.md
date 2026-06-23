# CLAUDE.md — 项目规则

## 环境
- 项目运行在 WSL (Ubuntu 20.04)
- 包管理用 poetry，禁止使用 pip
- Claude Code 的 Bash 工具运行在 Git Bash 中，执行 WSL 命令需通过 `wsl -d Ubuntu-24.04 -- bash -c "..."`

## Git
- 开发前先 `git pull` 检查远程更新
- 禁止直接在 main 或 dev 分支开发
- 若当前在 main/dev，先询问用户修改目的；无明确目的时，以修改者签名为分支名创建 feature 分支

## 技术栈
- 后端：FastAPI + Supabase + LangChain/LangGraph + Anthropic Claude
- 前端：uniapp-vue3

## 代码规范
- 所有注释使用中文
- 添加详细注释和调试日志，方便错误定位
- 每个代码文件顶部必须有简要说明该文件作用的文档字符串，例如：
```python
"""
流式对话 API

提供 SSE 流式响应的对话端点，使用 LangGraph 真正的 token 级流式输出。
"""
```

## .gitignore
- 修改 .gitignore 时只能追加新规则，禁止删除已有条目

## MCP 工具
- 已配置 codeGraph，使用前检查连接状态， 连接方式查看: ai-etf/docs/codegraph-setup.md。
