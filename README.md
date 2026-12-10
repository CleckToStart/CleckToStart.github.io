# 双语学术与工程主页

中文首页位于 `/`，英文首页位于 `/en/`。右上角语言按钮切换到同一页面的另一语种，包括项目和笔记详情。站点在构建时生成静态 HTML，内容单独保存在 Markdown、YAML 和 BibTeX 文件中。

## 本地预览

需要 Python 3.12（部署工作流使用的版本）。首次预览先安装依赖，之后每次更新内容后重新构建。

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe scripts/build.py
.venv\Scripts\python.exe -m http.server 8000 --bind 127.0.0.1 --directory _site
```

打开 [本地中文首页](http://127.0.0.1:8000/) 或 [本地英文首页](http://127.0.0.1:8000/en/)。`_site/` 是每次构建重新生成的目录。

## 从哪里填内容

| 内容 | 维护位置 |
| --- | --- |
| 中英文姓名、个人定位、邮箱、GitHub 主页、Scholar ID、研究方向 | `_config.yml` |
| 双语 Bio、导师与教育背景、申博计划 | `_pages/about.md` |
| 各栏目的标题和说明 | `_pages/` |
| 论文及附件链接 | `_bibliography/papers.bib` |
| 工程与开源项目 | `_projects/`，每个项目一个 Markdown 文件 |
| 科研、工作与学术服务 | `_data/experience.yml` |
| 技术博客或复现笔记 | `_posts/YYYY-MM-DD-title.md` |
| 首页动态 | `_news/YYYY-MM-DD-title.md`，首页显示最近四则 |
| 个人头像、论文或项目缩略图 | `assets/img/prof_pic.jpg`、`assets/img/teaser/` |
| 英文简历 | `assets/pdf/CV.pdf`，构建后简历页会显示预览和下载入口 |

`github` 填完整的个人主页 URL，`scholar_id` 填 Google Scholar 个人主页链接里的 `user` 值。补充中英文署名、单位与导师后，可在 Bio 最后一段加入已确认的目标入学时间和联系方式。

### 论文条目示例

以下内容用于说明字段格式。替换成自己的论文元数据后再加入数据库。

```bibtex
@inproceedings{unique-citation-key,
  title = {English paper title},
  title_zh = {中文译名},
  author = {Surname, Given and Coauthor, Given},
  booktitle = {Proceedings title},
  year = {2026},
  abstract = {English abstract},
  abstract_zh = {中文摘要},
  topics = {agents, engineering},
  selected = {true},
  pdf = {assets/pdf/paper.pdf},
  code = {},
  teaser = {assets/img/teaser/paper.png}
}
```

`topics` 使用 `_config.yml` 定义的方向键，支持多个值。`selected = {true}` 将论文加入首页候选，按年份倒序取前三篇。PDF 和缩略图可用站内路径或完整 HTTPS URL，代码链接可填仓库 URL。期刊论文可用 `journal` 替换 `booktitle`，`url` 可填出版页。论文页会自动生成可展开的 BibTeX。

### 项目、笔记与动态

项目文件示例 `_projects/example.md`。同样的文件格式也可用于笔记和动态，只需按日期命名并放到各自目录。`slug` 可省略，默认是文件名；如需设置，请用小写字母、数字和连字符。为作品编写各语言的 `## zh`、`## en` 正文，可用三级标题划分正文小节。

```markdown
---
title: {zh: "项目名称", en: "Project title"}
summary: {zh: "问题和主要贡献", en: "Problem and main contribution"}
date: 2026-12-01
selected: true
stack: [Python, TypeScript]
teaser: assets/img/teaser/project.png
teaser_alt: {zh: "架构图说明", en: "Architecture diagram description"}
code: ""
demo: ""
---
## zh

### 设计与实现
说明系统架构、负责的模块和关键决策。

### 验证结果
记录测试环境、基线及可核验的实测指标。

## en

### Design and implementation
Describe the system architecture, ownership, and key decisions.

### Evaluation
Record the setup, baseline, and measured results.
```

项目设置 `selected: true` 后可进入首页候选，首页最多显示最近三项。项目、笔记和动态可用 `draft: true` 保留草稿，构建时跳过该条目。

### 经历时间轴

将条目列表写入 `_data/experience.yml`。日期使用 `YYYY-MM` 或 `YYYY-MM-DD`，开始日期较晚的在前，结束日期可留空以显示「至今」。

```yaml
- start: "2026-09"
  end: ""
  kind: {zh: "科研", en: "Research"}
  title: {zh: "角色名称", en: "Role"}
  organization: {zh: "单位名称", en: "Institution"}
  summary: {zh: "职责、贡献与结果。", en: "Responsibilities, contributions, and outcomes."}
```

## 发布到 GitHub Pages

1. 在 GitHub 创建名为 `你的用户名.github.io` 的仓库，并把本站源码推送到 `main`。
2. 在仓库的 **Settings → Pages → Build and deployment → Source** 选择 **GitHub Actions**。
3. 在 **Actions** 查看 **Deploy GitHub Pages** 工作流。可手动运行一次，也可以推送到 `main` 触发部署。成功后，工作流会显示站点地址。

部署工作流自动使用 GitHub Pages 提供的站点地址，也支持项目仓库的子路径。使用已配置的自定义域名时，可在 `_config.yml` 的 `site_url` 写入完整站点根地址。 [GitHub Pages 自定义工作流文档](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)
