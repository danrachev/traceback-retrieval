# id: Q1
# group: A
# description: A crawler helper returns None, and indexing its result fails.
# narrative: get_links has no return statement, so it returns None. Grade 2: threads on functions that implicitly return None. Grade 1: this error from other sources of None.
# filename: crawler.py
import re

def get_links(html):
    links = re.findall(r'href="([^"]+)"', html)
    if not links:
        print("no links found")

page_html = '<a href="https://example.com/a">a</a> <a href="https://example.com/b">b</a>'
first_link = get_links(page_html)[0]
