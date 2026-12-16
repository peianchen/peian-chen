"""Check bilingual content, project scope, and local static references."""

from collections import Counter
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json
import hashlib
import re


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.links = []
        self.cards = 0
        self.details = 0
        self.filters = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = attrs.get("class", "").split()
        if attrs.get("id"):
            self.ids.append(attrs["id"])
        for key in ("href", "src"):
            if attrs.get(key):
                self.links.append(attrs[key])
        if tag == "article" and "project-card" in classes:
            self.cards += 1
        if tag == "details" and "project-details" in classes:
            self.details += 1
        if tag == "button" and attrs.get("data-filter"):
            self.filters.append(attrs["data-filter"])


def main():
    root = Path(__file__).resolve().parents[1] / "site"
    projects = json.loads((root.parent / 'content/case_studies.json').read_text(encoding='utf-8'))
    parsed = {}
    for relative in ("index.html", "en/index.html"):
        path = root / relative
        source = path.read_text(encoding="utf-8")
        page = Page()
        page.feed(source)
        assert not [key for key, count in Counter(page.ids).items() if count > 1]
        assert page.cards == page.details == len(projects), relative
        assert {"medical-imaging", "data-structures", "taipei-bus", "project-search", "pressible", "space-payload", "bioimage-analysis", "pva-pump"} <= set(page.ids)
        assert "early-work-title" not in page.ids
        assert not re.search(r"Rice-Variety|稻米品種|Wireless Robotic-Arm Carrier|無線機械手臂搬運載具", source)
        assert {"all", "imaging", "algorithms", "web", "research", "wearables", "space", "digital"} <= set(page.filters)
        assert len(page.filters) == len(set(page.filters))
        assert f'id="visible-count">{len(projects)}<' in source
        assert not re.search(r"INTERVIEW_GUIDE|面試|展現能力|REPOSITORIES MAPPED", source)
        assert any("NYCU-AFPGA-Labs" in link for link in page.links)
        assert {"featured", "coursework", "engineering-work"} <= set(page.ids)
        assert source.count('class="featured-card"') == 3
        assert "mailto:chen861019@gmail.com" in page.links
        assert any("NYCU-Data-Structures-Graph-Algorithms" in link for link in page.links)
        assert "https://taipei-bus-live.onrender.com/" in page.links
        assert "Ph.D. Student" in source and "Ph.D. Candidate" not in source
        assert "KiCad" in source and "Zephyr RTOS" in source
        assert source.count('class="capability-row"') == 10
        assert all(term in source for term in ("ECsnap", "SolidWorks", "COMSOL", "Embedded Linux", "2027", "PVA"))
        assert not re.search(r"resumeList|vno=|研發替代役|薪資|士林|tel:|salary", source, re.IGNORECASE)
        assert "Recovery FSM" in source and "ThermoPatch-nRF54L15" in source
        assert 'nrf54l15-mlx90614' not in source
        assert 'github.com/peianchen/ThermoPatch-nRF54L15' not in source
        assert not re.search(r"recovery-boundary verification|監測與恢復流程", source)
        assert source.count("<h1 ") == 1
        assert "2019" in source and "Biosensors &amp; Bioelectronics" in source
        parsed[path.resolve()] = page
    for path in root.glob('**/projects/*/index.html'):
        source = path.read_text(encoding='utf-8')
        if path.parent.name == 'nrf54l15-mlx90614':
            assert 'content="0; url=../thermopatch-nrf54l15/"' in source
            assert (path.parent.parent / 'thermopatch-nrf54l15/index.html').is_file()
            continue
        page = Page()
        page.feed(source)
        assert not [key for key, count in Counter(page.ids).items() if count > 1]
        assert {'purpose', 'architecture', 'workflow', 'decisions', 'evidence', 'walkthrough', 'analysis', 'reproduce', 'limits', 'sources'} <= set(page.ids)
        assert page.ids.index('evidence') < page.ids.index('walkthrough') < page.ids.index('architecture')
        assert page.ids.index('evidence') < page.ids.index('engineering') < page.ids.index('walkthrough')
        assert source.count('class="engineering-note"') == 1
        assert source.count('class="case-brief"') == 1
        assert source.count('class="implementation-case"') == 1
        assert source.count('<h1>') == 1
        assert 'og:image' in source and 'hreflang="en"' in source
        assert not re.search(r'INTERVIEW_GUIDE|面試|展現能力|C:/Users|vno=', source)
        assert 'github.com/peianchen/ThermoPatch-nRF54L15' not in source
        parsed[path.resolve()] = page
    briefs = json.loads((root.parent / 'content/project_briefs.json').read_text(encoding='utf-8'))
    focus = {}
    for file in (root.parent / 'content').glob('engineering-*.json'):
        notes = json.loads(file.read_text(encoding='utf-8'))
        assert not notes.keys() & focus.keys(), file
        focus.update(notes)
    assert focus.keys() == briefs.keys()
    public = {p["repo"] for p in projects if p["repo"]} | {"peianchen"}
    for path, page in parsed.items():
        for link in page.links:
            parts = urlsplit(link)
            if parts.netloc == "github.com" and parts.path.startswith("/peianchen/"):
                assert parts.path.split("/")[2] in public, (path, link)
                assert re.fullmatch(r"/peianchen/[^/]+/blob/[^/]+/.+\.md", parts.path, re.I), (path,link)
            assert parts.netloc != "raw.githubusercontent.com", (path,link)
    assert set(briefs) == {project['slug'] for project in projects}
    for slug, brief in briefs.items():
        assert len(brief['related']) == len(set(brief['related'])) == 2
        assert slug not in brief['related'] and set(brief['related']) <= set(briefs)
        for link in brief['links']:
            assert link['zh'] and link['en']
            assert urlsplit(link['url']).scheme == 'https'
            assert urlsplit(link['url']).netloc == 'github.com'
        for lang, folder in [('zh', ''), ('en', 'en')]:
            content = brief[lang]
            assert all(content[field].strip() for field in ('stage', 'card', 'output', 'evidence'))
            example = content['walkthrough']
            assert len(example['steps']) == 3 and example['title'] and example['takeaway']
            assert len({title for title, _ in example['steps']}) == 3
            rendered = (root / folder / 'projects' / slug / 'index.html').read_text(encoding='utf-8')
            for field in ('title', 'decision', 'check'):
                value = focus[slug][lang][field]
                assert value.strip() and escape(value) in rendered, (slug,lang,field)
            for field in ('output', 'evidence', 'stage'):
                assert escape(content[field]) in rendered, (slug, lang, field)
            for title, body in example['steps']:
                assert title.strip() and body.strip()
                assert escape(title) in rendered and escape(body) in rendered
            assert escape(example['takeaway']) in rendered
            for link in brief['links']:
                assert escape(link[lang]) in rendered and escape(link['url']) in rendered
            for related in brief['related']:
                assert f'href="../{related}/"' in rendered
    assert len(parsed) == 2 + 2 * len(projects)
    gallery_files = set()
    for project in projects:
        assert (root / 'img/projects' / (project['slug'] + '-share.png')).is_file()
        assert len(project['zh']['architecture']) == len(project['en']['architecture']) == 4
        assert len(project['zh']['analysis']) == len(project['en']['analysis']) >= 3
        for key in ('decisions', 'steps', 'results', 'reproduce'):
            assert len(project['zh'][key]) == len(project['en'][key]) >= 2, (project['slug'],key)
        for lang, folder in [('zh',''),('en','en')]:
            case = project[lang]
            html = (root / folder / 'projects' / project['slug'] / 'index.html').read_text(encoding='utf-8')
            if project.get('demo_url'):
                assert project['demo_url'] == 'https://taipei-bus-live.onrender.com/'
                assert f'href="{project["demo_url"]}"' in html
            assert not re.search(r'<(?:pre|code)\b|/raw/|/archive/|/releases/download/|\.zip\b',html)
            values = [case[k] for k in ('title','summary','purpose','limits','caption','source_note')]
            values.extend(case['reproduce'])
            for key in ('architecture','steps','decisions','results','analysis'):
                for heading, body in case[key]:
                    values.extend((heading,body))
            for value in values:
                assert value.strip() and escape(value) in html, (project['slug'],lang,value)
        assert project['gallery'], project['slug']
        for image in project['gallery']:
            assert image['zh']['caption'] and image['en']['caption']
            assert image['kind'] in {'prototype', 'historical', 'interface', 'analysis', 'simulation', 'cad'}
            for lang, folder in [('zh', ''), ('en', 'en')]:
                rendered = (root / folder / 'projects' / project['slug'] / 'index.html').read_text(encoding='utf-8')
                assert escape(image[lang]['title']) in rendered
                assert escape(image[lang]['caption']) in rendered
                asset=image[lang].get('src',image['src'])
                gallery_files.add(asset)
                assert asset in rendered
                if asset != image['src']:
                    assert image['src'] not in rendered
                if image['kind'] == 'interface':
                    assert 'result-figure--interface' in rendered
                    assert ('Application interface' if lang == 'en' else '操作介面') in rendered
    media = json.loads((root.parent / 'content/media-sources.json').read_text(encoding='utf-8'))
    assert {m['asset'] for m in media} == gallery_files
    for item in media:
        image_bytes = (root / item['asset']).read_bytes()
        assert hashlib.sha256(image_bytes).hexdigest() == item['sha256']
        if item.get('metadata_removed'):
            assert len(item['source_sha256']) == 64 and item['source_sha256'] != item['sha256']
            assert b'Exif\x00\x00' not in image_bytes and b'http://ns.adobe.com/xap/' not in image_bytes
    for relative in ('index.html', 'en/index.html'):
        homepage = (root / relative).read_text(encoding='utf-8')
        cards = re.findall(r'<article class="project-card\b.*?</article>', homepage, re.S)
        for project, card in zip(projects,cards):
            assert card.count(f'href="./projects/{project["slug"]}/"') == 1, project['slug']
            assert card.count(f'href="./projects/{project["slug"]}/#engineering"') == 1
            if not project['repo']:
                assert 'github.com/' not in card
            if project.get('demo_url'):
                assert f'href="{project["demo_url"]}"' in card
            lang = 'en' if relative.startswith('en/') else 'zh'
            assert escape(project[lang]['purpose']) in card
            assert escape(project[lang]['limits']) in card
            assert escape(briefs[project['slug']][lang]['output']) in card
            assert card.count('class="project-proof"') == 1
            assert escape(briefs[project['slug']][lang]['card']) in card
            assert escape(briefs[project['slug']][lang]['evidence']) in card
    for path, page in parsed.items():
        checked = 0
        for link in page.links:
            parts = urlsplit(link)
            if parts.scheme or parts.netloc:
                continue
            target = (path.parent / unquote(parts.path)).resolve() if parts.path else path
            if target.is_dir():
                target /= "index.html"
            assert target.is_relative_to(root.resolve()) and target.is_file(), link
            if parts.fragment:
                assert unquote(parts.fragment) in parsed[target].ids, link
            checked += 1
        print(f"{path.relative_to(root)}: {page.cards} cards, {page.details} details, {checked} local links OK")


if __name__ == "__main__":
    main()
