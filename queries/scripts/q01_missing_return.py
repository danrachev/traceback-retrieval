# id: Q1
# group: A
# description: A crawler helper returns None, and indexing its result fails.
# narrative: get_links has no return statement, so it returns None. Grade 2: threads on a function the user wrote that has no return statement (or a path that doesn't return). Grade 1: this error from other sources of None, such as list.sort() or re.search() finding no match.
# filename: crawler.py
import re

def get_links(html):
    links = re.findall(r'href="([^"]+)"', html)
    if not links:
        print("no links found")

page_html = '<a href="https://example.com/a">a</a> <a href="https://example.com/b">b</a>'
first_link = get_links(page_html)[0]
