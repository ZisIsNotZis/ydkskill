"""Fetch and count the official KONAMI SD47 product list (standard library only)."""
from collections import Counter
from hashlib import sha256
from html.parser import HTMLParser
import re
from urllib.error import URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

SOURCE_URL = "https://www.yugioh-card.com/japan/products/sd47/"
MAX_BYTES = 512 * 1024
SOURCE_SHA256 = "4225733e899c490d1758d90fb466e6efb87b65c513047e87abcf9a61f136eb9a"
REPRESENTATIVES = {
    "dtl14": ("青き眼の賢士", [14, 15, 16]),
    "dtl04": ("白き乙女", [4]),
    "dtl24": ("青き眼の祈り", [24]),
    "dtl22": ("エフェクト・ヴェーラー", [22, 23]),
    "dtl20": ("灰流うらら", [20]),
}


class DeckLists(HTMLParser):
    def __init__(self):
        super().__init__()
        self.groups = []
        self.current = None
        self.anchor = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "ul" and "cardlist" in attrs.get("class", "").split():
            self.current = []
            self.groups.append(self.current)
        if self.current is None:
            return
        if tag == "a":
            detail = re.fullmatch(r"#(dtl[0-9]{2})", attrs.get("href", ""))
            slot = re.fullmatch(r"list-([0-9]{2})", attrs.get("class", ""))
            self.anchor = (int(slot[1]), detail[1]) if detail and slot else None
        if tag == "img" and self.anchor:
            self.current.append((*self.anchor, attrs["alt"]))

    def handle_endtag(self, tag):
        if tag == "ul":
            self.current = None
        if tag in ("a", "ul"):
            self.anchor = None


def require(condition, message):
    if not condition:
        raise SystemExit(message)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch():
    # Normal TLS verification, no credentials, redirects, or page subresources.
    request = Request(SOURCE_URL, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
    try:
        with build_opener(NoRedirect()).open(request, timeout=12) as response:
            require(response.status == 200 and response.headers.get_content_type() == "text/html",
                    "expected HTTP 200 text/html from KONAMI")
            raw = response.read(MAX_BYTES + 1)
    except (URLError, TimeoutError) as error:
        raise SystemExit(f"could not read the official SD47 page: {error}") from error
    require(len(raw) <= MAX_BYTES, "official response exceeds 512 KiB")
    return raw


def main():
    raw = fetch()
    digest = sha256(raw).hexdigest()
    identity = ("same bytes as reviewed snapshot" if digest == SOURCE_SHA256
                else "different bytes; check current page against the cited anchors")
    print(f"SD47 live sha256={digest} ({identity})")
    page = raw.decode("utf-8")
    parser = DeckLists()
    parser.feed(page)
    parser.close()
    # Bonus pack has no #dtlXX links in its own cardlist; do not count those images.
    lists = [rows for rows in parser.groups if rows]
    require(len(lists) == 2, f"expected two fixed deck lists, got {len(lists)}")
    main_deck, extra_deck = lists
    require([row[0] for row in main_deck] == list(range(1, 41)), "bad Main slot sequence")
    require([row[0] for row in extra_deck] == list(range(41, 51)), "bad Extra slot sequence")
    require("デッキ：1個(カード50枚)" in page and "1パック(カード5枚入り)" in page,
            "missing boxed-content boundary")
    print(f"Main={len(main_deck)} Extra={len(extra_deck)} Side={50-len(main_deck)-len(extra_deck)} (boxed deck only)")
    print(f"Distinct printed names: Main={len(Counter(row[2] for row in main_deck))} "
          f"Extra={len(Counter(row[2] for row in extra_deck))}")
    require('id="dtl37"' in page, "missing True Light detail anchor")
    for anchor, (name, slots) in REPRESENTATIVES.items():
        got = [(slot, printed) for slot, detail, printed in main_deck if detail == anchor]
        require(got == [(slot, name) for slot in slots], f"list mismatch for {anchor}: {got}")
        require(f'id="{anchor}"' in page and f"<h3>{name}</h3>" in page, f"missing detail: {anchor}")
        print(f"#{anchor} {name} ×{len(got)} (Main slots {','.join(map(str, slots))})")


if __name__ == "__main__":
    main()
