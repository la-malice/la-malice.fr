import json
import re
import sys
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

class Publications(HTMLParser):
    def __init__(self):
        super().__init__()
        self.link = None
        self.posts = {}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'a':
            href = attrs.get('href', '')
            self.link = href if re.fullmatch(r'/lamaliceimprovise/(?:p|reel)/[\w-]+/', href) else None
        if tag == 'img' and self.link and attrs.get('src', '').startswith('https://'):
            description = attrs.get('alt', '')
            match = re.search(r' on ([A-Z][a-z]+) (\d{1,2}), (\d{4})\.', description)
            published = None
            if match:
                month, day, year = match.groups()
                months = 'January February March April May June July August September October November December'.split()
                if month in months:
                    published = date(int(year), months.index(month)+1, int(day)).isoformat()
            self.posts.setdefault(self.link, {
                'url': 'https://www.instagram.com' + self.link,
                'date_publication': published,
                'description_source': description,
                'miniature_source': attrs['src'],
            })

    def handle_endtag(self, tag):
        if tag == 'a':
            self.link = None
