"""Flask 展示：读取 items.csv，渲染列表页，支持不区分大小写的关键词搜索。"""

import csv
from pathlib import Path

from flask import Flask, render_template, request

BASE = Path(__file__).resolve().parent
CSV_PATH = BASE / "items.csv"

# 代码与模板平铺在同一层，显式指定模板目录
app = Flask(__name__, template_folder=str(BASE))


def load_items():
    """每次请求重新读 CSV，爬虫更新数据后刷新页面即可看到。"""
    with CSV_PATH.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


@app.route("/")
def index():
    q = request.args.get("q", "").strip()
    all_items = load_items()
    items = all_items
    if q:
        needle = q.casefold()
        items = [row for row in all_items if needle in row["title"].casefold()]
    # q 与 items 交给 Jinja2，模板里的 {{ }} 默认自动转义，避免 XSS。
    return render_template("index.html", items=items, q=q, total=len(all_items))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)