import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from parser import parse_alljobs_home, parse_notice_page, filter_items

HOME = """
<html><body><h2>Government Jobs</h2>
<div class="card"><h4>Anti-Corruption Commission(ACC)</h4><h6>Openings: 8</h6><a href="/acc">See Openings</a></div>
<div class="card"><h4>Bangladesh Bureau of Statistics(BBS)</h4><h6>Openings: 17</h6><a href="https://bbs.teletalk.com.bd/">See Openings</a></div>
</body></html>"""

NOTICE = """
<html><head><title>BPSC Notice</title></head><body><h1>52nd BCS Circular</h1>
<p>Apply by 31 Dec 2026. Published 01 Dec 2026.</p>
<a href="/files/circular.pdf">Circular PDF</a><a href="https://bpsc.teletalk.com.bd/">Apply online</a>
</body></html>"""

items = parse_alljobs_home(HOME)
assert len(items) == 2, items
assert items[0]["organization"].startswith("Anti-Corruption") and items[0]["openings"] == 8
assert items[1]["openings"] == 17
assert len(filter_items(items, ["statistics"], 10)) == 1
n = parse_notice_page(NOTICE, "https://bpsc.gov.bd/notice")
assert n["title"] == "52nd BCS Circular" and n["pdfUrls"] and "31 Dec 2026" in n["datesFound"], n
print("ALL TESTS PASS", items, n)
