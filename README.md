# 抓取 → CSV → Flask 展示

2026 秋《数字媒体程序设计》第 06 讲实验：用 requests + BeautifulSoup 合规抓取公开练习站
[books.toscrape.com](https://books.toscrape.com/)，去重后写入 CSV，再用 Flask 渲染列表页并提供搜索。

- 学号：2025310543
- 姓名：黄偌宸
- 班级：数字媒体 1 班

## 文件说明

| 文件 | 作用 |
| --- | --- |
| `crawler.py` | 读 robots.txt、带 UA/超时/重试抓 3 页、按 URL 去重、写 `items.csv` |
| `app.py` | Flask 应用，读取 CSV，渲染列表页与关键词搜索 |
| `index.html` | 列表页模板，Jinja2 自动转义（与 `app.py` 同层，已指定模板目录） |
| `items.csv` | 抓取结果，60 条，字段 title / price / rating / url，UTF-8 带 BOM |
| `合规说明.md` | 抓取范围、频率、用途与自律参数 |
| `requirements.txt` | 依赖版本 |

## 运行方法

```bat
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

python crawler.py
python app.py
```

浏览器打开 <http://127.0.0.1:5000/> 查看列表，`/?q=art` 测试搜索。
重新运行 `crawler.py` 会覆盖仓库里的 `items.csv`。

## 实测结果

- 抓取 3 页，每页 20 条，共 **60 条**，URL 无重复；`items.csv` 为 UTF-8 带 BOM，Excel 直接打开不乱码。
- 搜索 `art` 命中 5 条，`the` 命中 24 条，`travel` 命中 0 条并显示空结果提示，与 CSV 统计一致。
- `?q=<script>alert(1)</script>` 被转义为文本显示，无 XSS。

## 合规

- robots.txt 实测返回 404，视为未声明限制；仍自律：自定义 UA、10 秒超时、最多 3 次重试、页间隔 1 秒、仅抓 3 页列表页、仅 GET。
- 数据仅用于课程实验，不公开分发、不商用。详见 [合规说明.md](合规说明.md)。

## 截图

![列表页](图_list.png)

![搜索对比](图_search.png)

![爬虫运行记录](图_crawl.png)