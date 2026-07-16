import json
import os
import logging
from dataclasses import dataclass
from typing import Any
from urllib.parse import quote_plus

import requests


@dataclass(frozen=True)
class SearchItem:
    id: str
    title: str
    summary: str = ""


class ContentProvider:
    def __init__(self):
        self.content_url_template = (os.getenv("CONTENT_API_URL_TEMPLATE") or "").strip()
        self.search_url_template = (os.getenv("CONTENT_SEARCH_URL_TEMPLATE") or "").strip()
        self.timeout = float(os.getenv("CONTENT_API_TIMEOUT", "20"))
        self.token = (os.getenv("CONTENT_API_TOKEN") or "").strip() or None
        self.debug = (os.getenv("CONTENT_DEBUG", "0") or "").strip().lower() in {"1", "true", "yes", "y"}

    # def _headers(self):
    #     headers = {"Accept": "application/json"}
    #     if self.token:
    #         headers["Authorization"] = f"Bearer {self.token}"
    #     return headers
    def _headers(self):
        headers = {"Accept": "application/json"}
        if self.token:
            headers["Cookie"] = f"AVS={self.token}"
        return headers

    def _redact_headers(self, headers: dict[str, str]):
        out = dict(headers)
        for k in list(out.keys()):
            if k.lower() in {"authorization", "cookie"}:
                out[k] = "<redacted>"
        return out

    def _get(self, url: str):
        headers = self._headers()
        if self.debug:
            logging.info(f"[content] GET {url} headers={self._redact_headers(headers)} timeout={self.timeout}")

        resp = requests.get(url, headers=headers, timeout=self.timeout)
        if self.debug:
            logging.info(f"[content] RESP {resp.status_code} url={resp.url}")
        return resp

    def _log_error_body(self, resp: requests.Response):
        if not self.debug:
            return
        try:
            text = resp.text or ""
        except Exception:
            text = ""
        text = text[:500].replace("\r", " ").replace("\n", " ")
        logging.info(f"[content] BODY(0..500) {text}")

    def fetch_content(self, content_id: str):
        if not self.content_url_template:
            raise RuntimeError("未配置 CONTENT_API_URL_TEMPLATE")

        url = self.content_url_template.replace("{id}", str(content_id))
        resp = self._get(url)
        if resp.status_code >= 400:
            self._log_error_body(resp)
        resp.raise_for_status()
        data = resp.json()

        title = data.get("title") or data.get("name") or str(content_id)
        content = data.get("content") or data.get("text") or data.get("body") or ""
        if not isinstance(content, str):
            content = json.dumps(content, ensure_ascii=False)
        return str(title), content

    def search(self, keyword: str, page: int = 1, limit: int = 5):
        if not self.search_url_template:
            raise RuntimeError("未配置 CONTENT_SEARCH_URL_TEMPLATE")

        url = (
            self.search_url_template.replace("{q}", quote_plus(keyword))
            .replace("{keyword}", quote_plus(keyword))
            .replace("{page}", str(page))
            .replace("{limit}", str(limit))
        )
        resp = self._get(url)
        if resp.status_code >= 400:
            self._log_error_body(resp)
        resp.raise_for_status()
        data: Any = resp.json()

        items = None
        if isinstance(data, dict):
            items = data.get("items") or data.get("data") or data.get("list") or data.get("results")
        if not isinstance(items, list):
            raise RuntimeError("搜索接口返回结构不支持（需要 items/list/data/results 为数组）")

        out: list[SearchItem] = []
        for it in items[:limit]:
            if not isinstance(it, dict):
                continue
            cid = it.get("id") or it.get("content_id") or it.get("uuid") or it.get("key")
            if cid is None:
                continue
            title = it.get("title") or it.get("name") or str(cid)
            summary = it.get("summary") or it.get("desc") or it.get("brief") or ""
            out.append(SearchItem(id=str(cid), title=str(title), summary=str(summary)))
        return out


_provider: ContentProvider | None = None


def get_provider():
    global _provider
    if _provider is None:
        _provider = ContentProvider()
    return _provider
