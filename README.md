# 赵柞旭 · 个人主页 (Zuoxu Zhao)

在线访问 / Live Site：[https://clecktostart.github.io/](https://clecktostart.github.io/) （English: [https://clecktostart.github.io/en/](https://clecktostart.github.io/en/)）

个人学术与工程主页源码仓库，涵盖个人简介、教育与工作经历、学术论文、开源项目与科研笔记。

## 本地构建与预览

```powershell
.venv\Scripts\python.exe scripts/build.py
.venv\Scripts\python.exe -m http.server 8000 --bind 127.0.0.1 --directory _site
```

## 内容维护位置

- 基本信息与研究方向：`_config.yml`、`_pages/about.md`
- 教育与工程经历：`_data/experience.yml`
- 学术论文：`_bibliography/papers.bib`
- 开源项目 / 笔记 / 动态：`_projects/`、`_posts/`、`_news/`
- 静态资源（头像、PDF 简历等）：`assets/img/`、`assets/pdf/`

推送至 `main` 分支后，由 `.github/workflows/pages.yml` 自动构建并部署至 GitHub Pages。
