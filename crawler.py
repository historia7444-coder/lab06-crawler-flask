"""合规爬虫：抓取 books.toscrape.com 前 3 页图书信息，去重后写入 items.csv。

抓取前先读 robots.txt；请求带自定义 UA、超时与重试；页间隔 1 秒，仅用 GET。
"""

import csv
import sys
import time
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

BASE = "https://books.toscrape.com/"
START = "index.html"
UA = "EDU-Crawler/1.0 (student lab; contact: 2025310543@example.edu)"
TIMEOUT = 10
MAX_PAGES = 3
DELAY = 1.0

HERE = Path(__file__).resolve().parent
OUT = HERE / "items.csv"


def build_session() -> requests.Session:
    """带 UA、超时和重试的会话。429 与 5xx 自动重试 3 次，退避 0.5 秒。"""
    session = requests.Session()
    session.headers.update({"User-Agent": UA})
    retry = Retry(
        total=3,
        backoff_factor=0.5,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=("GET",),
        raise_on_status=False,
    )
    session.mount("https://", HTTPAdapter(max_retries=retry))
    return session


def read_robots(session: requests.Session) -> None:
    """先读 robots.txt，把状态码和结论打印出来。"""
    resp = session.get(urljoin(BASE, "robots.txt"), timeout=TIMEOUT)
    print(f"GET /robots.txt -> HTTP {resp.status_code}, {len(resp.content)} bytes")
    if resp.status_code == 200:
        print(resp.text.strip())
    elif resp.status_code == 404:
        print("结论：站点未声明 robots 规则（404），按无限制处理，但仍保持自律。")
    else:
        print(f"结论：robots.txt 返回 {resp.status_code}，停止抓取。")
        sys.exit(1)


def parse_page(html: str, page_url: str):
    """从一页里取出图书条目和下一页链接。"""
    soup = BeautifulSoup(html, "html.parser")
    rows = []
    for card in soup.select("article.product_pod"):
        link = card.select_one("h3 a")
        price = card.select_one("p.price_color")
        rating = card.select_one("p.star-rating")
        rows.append(
            {
                "title": link["title"].strip(),
                "price": price.get_text(strip=True),
                "rating": rating["class"][1],
                "url": urljoin(page_url, link["href"]),
            }
        )
    nxt = soup.select_one("li.next a")
    next_url = urljoin(page_url, nxt["href"]) if nxt else None
    return rows, next_url


def main() -> None:
    session = build_session()
    read_robots(session)

    seen = set()
    items = []
    skipped = 0
    page_url = urljoin(BASE, START)
    for page in range(1, MAX_PAGES + 1):
        resp = session.get(page_url, timeout=TIMEOUT)
        raw = resp.content
        # 站点响应头未声明 charset，requests 会按 ISO-8859-1 猜测，价格符号会变乱码；
        # 页面本身是 UTF-8，显式解码。
        rows, next_url = parse_page(raw.decode("utf-8"), page_url)
        added = 0
        for row in rows:
            if row["url"] in seen:
                skipped += 1
                continue
            seen.add(row["url"])
            items.append(row)
            added += 1
        print(
            f"第 {page} 页 {page_url} -> HTTP {resp.status_code}, "
            f"{len(raw)} bytes, 解析 {len(rows)} 条, 新增 {added} 条, 累计 {len(items)} 条"
        )
        if page < MAX_PAGES:
            if not next_url:
                print("没有下一页，提前结束。")
                break
            page_url = next_url
            time.sleep(DELAY)

    with OUT.open("w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=["title", "price", "rating", "url"])
        writer.writeheader()
        writer.writerows(items)

    print(f"写入 {OUT.name}：{len(items)} 条（表头 + {len(items)} 行），字段 title/price/rating/url，UTF-8 带 BOM")
    print(f"URL 去重：重复 {skipped} 条，保留 {len(items)} 条")
    if len(items) < 60:
        print("警告：记录少于 60 条。", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()