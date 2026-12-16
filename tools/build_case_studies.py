"""Build the complete bilingual project collection from reviewed source content."""
from html import escape as e
import json
from pathlib import Path
import textwrap

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'site'
BASE = 'https://peianchen.github.io/peian-chen/'
PROJECTS = json.loads((ROOT / 'content/case_studies.json').read_text(encoding='utf-8'))
BRIEFS = json.loads((ROOT / 'content/project_briefs.json').read_text(encoding='utf-8'))
FOCUS = {}
for file in sorted((ROOT / 'content').glob('engineering-*.json')):
    studies = json.loads(file.read_text(encoding='utf-8'))
    if FOCUS.keys() & studies.keys():
        raise ValueError(f'Duplicate engineering note in {file.name}')
    FOCUS.update(studies)
if FOCUS.keys() != BRIEFS.keys():
    raise ValueError(f'Unmatched engineering notes: {FOCUS.keys() ^ BRIEFS.keys()}')

TRACKS = {
    'wearables': {'thermopatch', 'thermopatch-v2', 'pressible', 'thermopatch-nrf54l15',
                  'galaxy-watch', 'biosignal-dashboard'},
    'space': {'spacecellcam', 'space-payload', 'gravity-controller', 'space-bmc', 'rpm-orientation'},
    'digital': {'afpga', 'space-bmc', 'sky130-counter'},
}


def svg_text(text, x, y, size=20, fill='#eff6ff', width=22):
    lines = textwrap.wrap(text, width=width, break_long_words=False)
    return ''.join(f'<text x="{x}" y="{y+i*(size+8)}" fill="{fill}" font-size="{size}">{e(line)}</text>' for i,line in enumerate(lines))


def diagram(p):
    blocks = []
    for i,label in enumerate(p['nodes']):
        x = 38+i*292
        blocks.append(f'<rect x="{x}" y="225" width="250" height="120" rx="12" fill="#102846" stroke="#69b7ff"/>{svg_text(f"0{i+1}",x+20,256,15,"#a4b9d6")}{svg_text(label,x+20,293,18,width=18)}')
        if i<3:
            blocks.append(f'<path d="M{x+250} 285h40l-9 -7m9 7l-9 7" fill="none" stroke="#69b7ff" stroke-width="2"/>')
    title_size=42 if len(p['name'])<28 else 32
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 450" role="img" aria-labelledby="title desc">
<title id="title">{e(p['name'])} architecture</title><desc id="desc">{e(' to '.join(p['nodes']))}. Source-derived explanatory diagram.</desc>
<defs><pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#1a3352"/></pattern></defs><rect width="1200" height="450" fill="#060d1c"/><rect width="1200" height="450" fill="url(#grid)"/>
<g font-family="monospace">{svg_text(p['domain'],38,60,17,'#69b7ff',70)}{svg_text(p['name'],38,126,title_size,width=60)}{svg_text(p['tags'],38,175,17,'#a4b9d6',100)}{''.join(blocks)}{svg_text('ARCHITECTURE / EXPLANATORY DIAGRAM',38,406,15,'#a4b9d6',80)}</g></svg>'''


def notes(entries):
    return ''.join(f'<article class="case-note"><h3>{e(title)}</h3><p>{e(text)}</p></article>' for title,text in entries)


def public_link(p,lang, *, card=False):
    if p.get('demo_url'):
        return e(p['demo_url']), ('Open live map' if lang=='en' else '開啟即時地圖')
    if p['repo']:
        label='Project documentation' if lang=='en' else ('專案文件' if card else '閱讀專案文件')
        return e(p['sources'][0]['url']), label
    return '../../#contact', ('Discuss this project' if lang=='en' else '聯絡討論專案')


def render(p,lang):
    en=lang=='en'
    c=p[lang]
    brief=BRIEFS[p['slug']][lang]
    prefix='../../../' if en else '../../'
    home='../../'
    route=('en/' if en else '')+f"projects/{p['slug']}/"
    other=prefix+('' if en else 'en/')+f"projects/{p['slug']}/"
    labels={
        'purpose': 'Purpose and use' if en else '目的與用途',
        'architecture':'System architecture' if en else '系統架構',
        'workflow':'Operating workflow' if en else '操作流程',
        'decisions':'Design decisions' if en else '設計選擇',
        'evidence':'Results' if en else '成果與驗證',
        'engineering':'Engineering analysis' if en else '工程分析',
        'walkthrough':'Implementation in focus' if en else '實作拆解',
        'analysis':'Interpreting results' if en else '結果判讀',
        'reproduce':'Explore and reproduce' if en else '閱讀與重現',
        'limits':'Scope and limitations' if en else '範圍與限制',
        'sources':'Sources' if en else '資料來源'
    }
    sections=[]
    toc=[]
    def section(anchor,body,classes=''):
        toc.append((anchor,labels[anchor]))
        sections.append(f'<section class="case-section {classes}" id="{anchor}"><p class="section-index">{len(toc):02} / {anchor.upper()}</p><h2>{labels[anchor]}</h2>{body}</section>')

    gallery=[]
    kinds={
        'prototype':('原型照片','Prototype photograph'),
        'simulation':('模擬結果','Simulation result'),
        'analysis':('分析輸出','Analysis output'),
        'interface':('操作介面','Application interface'),
        'cad':('CAD 設計圖','CAD rendering'),
        'historical':('歷史紀錄','Archived result')
    }
    for im in p.get('gallery',[]):
        text=im[lang]
        kind=kinds[im['kind']][1 if en else 0]
        path=prefix+text.get('src',im['src'])
        image_class=' result-figure--interface' if im['kind']=='interface' else ''
        if image_class and im['width'] > im['height']:
            image_class=' result-figure--interface-wide'
        if im.get('wide'):
            image_class+=' result-figure--full'
        gallery.append(f'''<figure class="result-figure{image_class}"><a class="result-image" href="{path}" target="_blank" rel="noreferrer" aria-label="{e(text['title'])} — {'open full size' if en else '開啟原圖'}"><img src="{path}" width="{im['width']}" height="{im['height']}" loading="lazy" decoding="async" alt="{e(text['title'])}"></a><figcaption><lumen-badge variant="outline">{kind}</lumen-badge><h3>{e(text['title'])}</h3><p>{e(text['caption'])}</p><a href="{path}" target="_blank" rel="noreferrer">{'Open full size' if en else '查看原圖'} ↗</a></figcaption></figure>''')
    results=f'<div class="case-note-grid">{notes(c["results"])}</div>'
    if p.get('validation'):
        v=p['validation']
        label=f"{v['date']} / {v['tool']}: {v['checks']} checks, 0 failures." if en else f"{v['date']} / {v['tool']}：{v['checks']} 項檢查通過。"
        results=f'<div class="validation-record"><strong>{e(label)}</strong><p>{"Functional simulation. " if en else "功能模擬。"}<a href="https://github.com/peianchen/{p["repo"]}/blob/{p["branch"]}/{v["report"]}">{"Run record" if en else "執行紀錄"} ↗</a></p></div>'+results
    if gallery:
        results='<div class="result-gallery">'+''.join(gallery)+'</div>'+results
    section('evidence',results)
    focus = FOCUS[p['slug']][lang]
    section('engineering', f'''<article class="engineering-note">
<h3>{e(focus["title"])}</h3>
<p>{e(focus["decision"])}</p>
<p class="engineering-check">{e(focus["check"])}</p>
</article>''')
    example=brief['walkthrough']
    stages=''.join(f'<li><h4>{e(title)}</h4><p>{e(body)}</p></li>' for title,body in example['steps'])
    reading=''.join(f'<li><a href="{e(link["url"])}">{e(link[lang])} ↗</a></li>' for link in BRIEFS[p['slug']]['links'])
    reading=f'<div class="case-reading"><h3>{"Technical documentation" if en else "技術文件與驗證紀錄"}</h3><ul>{reading}</ul></div>' if reading else ''
    section('walkthrough',f'<article class="implementation-case"><h3>{e(example["title"])}</h3><ol class="implementation-steps">{stages}</ol><p class="implementation-takeaway">{e(example["takeaway"])}</p></article>{reading}')
    section('purpose',f'<p class="case-context">{e(c["purpose"])}</p>')
    architecture=''.join(f'<lumen-card class="architecture-part" variant="muted"><small>0{i+1}</small><h3>{e(title)}</h3><p>{e(text)}</p></lumen-card>' for i,(title,text) in enumerate(c['architecture']))
    diagram_html=f'<figure class="case-figure"><img src="{prefix}img/projects/{p["slug"]}.svg" width="1200" height="450" loading="lazy" alt="{e(" → ".join(p["nodes"]))}"><figcaption>{e(c["caption"])} <a href="{prefix}img/projects/{p["slug"]}.svg" target="_blank" rel="noreferrer">{"Open architecture diagram" if en else "查看架構圖原尺寸"} ↗</a></figcaption></figure>'
    section('architecture',diagram_html+f'<div class="architecture-parts">{architecture}</div>')
    flow=''.join(f'<details class="flow-step" {"open" if i==0 else ""}><summary><span>0{i+1}</span>{e(title)}</summary><p>{e(text)}</p></details>' for i,(title,text) in enumerate(c['steps']))
    section('workflow',f'<div class="flow-explorer">{flow}</div>')
    if c.get('decisions'):
        section('decisions',f'<div class="case-note-grid">{notes(c["decisions"])}</div>')
    section('analysis',f'<div class="analysis-grid">{notes(c["analysis"])}</div>')
    section('reproduce','<ol class="case-checklist">'+''.join(f'<li>{e(step)}</li>' for step in c['reproduce'])+'</ol>')
    section('limits',f'<p>{e(c["limits"])}</p>','case-limits')
    source_links=''.join(f'<li><a href="{e(s["url"])}">{e(s["label"])} ↗</a></li>' for s in p['sources'])
    provenance=('Selected images retain their visual content. Captions distinguish prototype photographs, application interfaces, archived records, analysis and simulations.' if en else '入選圖像保留原始畫面內容，圖說分別註明原型照片、操作介面、歷史紀錄、分析輸出或模擬。') if gallery else ('This page documents source code, interfaces and existing records; it does not use illustrative images as result evidence.' if en else '本頁以原始碼、介面規格與既有紀錄說明，不以裝飾圖片代替成果證據。')
    provenance=e(c.get('source_note',provenance))
    listing=f'<ul class="case-sources">{source_links}</ul>' if source_links else ''
    section('sources',f'{listing}<p>{provenance}</p>')

    by_slug={q['slug']:q for q in PROJECTS}
    candidates=[by_slug[slug] for slug in BRIEFS[p['slug']]['related']]
    related=''.join(f'<a class="related-project" href="../{q["slug"]}/"><small>{e(q["domain"])}</small><strong>{e(q["name"])}</strong><span>{"Explore project" if en else "閱讀專案介紹"} →</span></a>' for q in candidates[:2])
    tags=''.join(f'<lumen-badge variant="outline">{e(tag.strip())}</lumen-badge>' for tag in p['tags'].split('/'))
    repo_url,action=public_link(p,lang)
    if not p['repo'] and (reading or 'github.com/' in source_links):
        # Private projects can reference only the public profile, never their repositories.
        for link in BRIEFS[p['slug']]['links'] + p['sources']:
            if 'github.com/' in link['url'] and not link['url'].startswith('https://github.com/peianchen/peianchen/'):
                raise ValueError(f'Check private reference for {p["slug"]}')
    status=e(brief['stage'])
    brief_html=f'<dl class="case-brief"><div><dt>{"Built output" if en else "實作產出"}</dt><dd>{e(brief["output"])}</dd></div><div><dt>{"Available evidence" if en else "可查核內容"}</dt><dd>{e(brief["evidence"])}</dd></div></dl>'
    section_links=''.join(f'<a href="#{anchor}">{label}</a>' for anchor,label in toc)
    fonts='https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&amp;family=Noto+Sans+TC:wght@400;500;700;900&amp;family=Space+Grotesk:wght@500;600;700&amp;display=swap'
    return f'''<!doctype html>
<html lang="{'en' if en else 'zh-Hant'}" data-theme="midnight"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(p['name'])} | Pei An Chen</title><meta name="description" content="{e(c['summary'])}"><meta name="theme-color" content="#060d1c">
<link rel="canonical" href="{BASE+route}"><link rel="alternate" hreflang="zh-Hant" href="{BASE}projects/{p['slug']}/"><link rel="alternate" hreflang="en" href="{BASE}en/projects/{p['slug']}/">
<meta property="og:type" content="article"><meta property="og:title" content="{e(p['name'])} | Pei An Chen"><meta property="og:description" content="{e(c['summary'])}"><meta property="og:url" content="{BASE+route}"><meta property="og:image" content="{BASE}img/projects/{p['slug']}-share.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{prefix}favicon.svg" type="image/svg+xml"><link href="{fonts}" rel="stylesheet"><link rel="stylesheet" href="{prefix}assets/ui.css"><link rel="stylesheet" href="{prefix}design-tokens.css"><link rel="stylesheet" href="{prefix}style.css"><link rel="stylesheet" href="{prefix}case-studies.css"><link rel="stylesheet" href="{prefix}portfolio-ui.css"><script type="module" src="{prefix}assets/ui.js"></script></head>
<body class="case-page"><a class="skip-link" href="#main">{'Skip to content' if en else '跳到主要內容'}</a><div class="scroll-meter" aria-hidden="true"><span id="scroll-progress"></span></div>
<header class="site-header" id="top"><a class="brand" href="{home}"><span class="brand-mark">PA</span><span class="brand-copy"><strong>PEIAN.LAB</strong><small>ENGINEERING SYSTEMS</small></span></a>
<nav class="case-header-nav" aria-label="{'Navigation' if en else '導覽'}"><a href="{home}#projects">{'All projects' if en else '全部專案'}</a><a href="{home}#contact">{'Contact' if en else '聯絡'}</a></nav>
<div class="header-actions"><a class="language-switch" href="{other}" lang="{'zh-Hant' if en else 'en'}" aria-label="{'切換至中文' if en else 'Switch to English'}">{'中文' if en else 'EN'}</a><button class="theme-toggle" aria-label="{'Toggle theme' if en else '切換明暗主題'}" aria-pressed="false"><span class="theme-toggle__track"><span class="theme-toggle__knob"></span></span><span class="theme-toggle__label">MODE</span></button></div></header>
<main id="main" class="section-shell"><div class="case-hero"><a class="case-back" href="{home}#projects">← {'All projects' if en else '返回專案列表'}</a><div class="case-meta"><span class="section-index">{e(p['domain'])}</span><lumen-badge variant="outline">{status}</lumen-badge></div><p class="case-name">{e(p['name'])}</p><h1>{e(c['title'])}</h1><p class="case-lead">{e(c['summary'])}</p><div class="case-tags">{tags}</div><div class="case-actions"><a class="button button--primary" href="#evidence">{'Explore results' if en else '查看成果與圖像'} ↓</a><a class="button button--ghost" href="{repo_url}">{action} ↗</a></div></div>
{brief_html}
<div class="case-layout"><nav class="case-toc" aria-label="{'On this page' if en else '頁面目錄'}">{section_links}</nav><div class="case-body">{''.join(sections)}</div></div>
<section class="case-related"><h2>{'Continue exploring' if en else '繼續探索'}</h2><div>{related}</div></section></main>
<footer class="site-footer"><span>© 2026 PEI AN CHEN</span><a href="{home}#projects">{f'All {len(PROJECTS)} projects' if en else f'查看全部 {len(PROJECTS)} 個專案'} ↗</a></footer></body></html>'''


def update_home():
    import re
    for lang,relative,prefix in [('zh','index.html','./'),('en','en/index.html','./')]:
        path=SITE/relative
        text=path.read_text(encoding='utf-8')
        by_slug = {p['slug']:p for p in PROJECTS}
        seen = set()
        def update(match):
            card=match[0]
            slug=re.search(r'href="\./projects/([a-z0-9-]+)/"',card)[1]
            p=by_slug[slug]
            assert slug not in seen, slug
            seen.add(slug)
            categories = re.search(r'data-category="([^"]+)"',card)[1].split()
            categories = [k for k in categories if k not in TRACKS]
            categories.extend(k for k, members in TRACKS.items() if slug in members)
            card=re.sub(r'data-category="[^"]+"',f'data-category="{" ".join(categories)}"',card,count=1)
            card=re.sub(r'<span class="project-number">.*?</span>',f'<span class="project-number">{len(seen):02}</span>',card)
            focus=FOCUS[slug][lang]
            topic=f'<a class="focus-link" href="./projects/{slug}/#engineering">{e(focus["title"])} <span aria-hidden="true">→</span></a>'
            card=re.sub(r'<a class="focus-link".*?</a>\s*','',card,flags=re.S)
            card=card.replace('<details class="project-details">',topic+'\n          <details class="project-details">')
            brief=BRIEFS[p['slug']][lang]
            # Keep the expandable summary in sync with the case, including evidence limits.
            fields = iter((p[lang]['purpose'], brief['output'], p[lang]['limits']))
            card,count=re.subn(r'<dd>.*?</dd>',lambda _:f'<dd>{e(next(fields))}</dd>',card,flags=re.S)
            assert count==3, slug
            if p['repo']:
                url,label=public_link(p,lang,card=True)
                doc=f'<a class="project-link" href="{url}" aria-label="{e(p["name"])}: {label}">{label} ↗</a>'
                card=re.sub(r'<a class="project-link" href="https://[^"]+".*?</a>',lambda _:doc,card,flags=re.S)
            card,count=re.subn(r'(<h3>.*?</h3>)<p>.*?</p>',lambda m:m[1]+f'<p>{e(brief["card"])}</p>',card,count=1,flags=re.S)
            assert count==1, p['slug']
            proof=f'<p class="project-proof"><strong>{"Evidence" if lang=="en" else "可看內容"}</strong>{e(brief["evidence"])}</p>'
            card=re.sub(r'<p class="project-proof">.*?</p>\s*','',card,flags=re.S)
            card=card.replace('<ul class="tag-list">',proof+'\n          <ul class="tag-list">',1)
            existing_link = re.compile(r'<a\b[^>]*href="'+re.escape(prefix+'projects/'+p['slug']+'/')+r'"[^>]*>.*?</a>', re.S)
            matches = list(existing_link.finditer(card))
            if matches:
                # Rebuilding must preserve one detail link per card.
                for duplicate in reversed(matches[1:]):
                    card=card[:duplicate.start()]+card[duplicate.end():]
                return card
            label='Explore the complete project' if lang=='en' else '完整專案介紹'
            return card.replace('</article>',f'<a class="project-link project-link--case" href="{prefix}projects/{p["slug"]}/">{label} →</a>\n        </article>')
        text=re.sub(r'<article class="project-card\b.*?</article>',update,text,flags=re.S)
        assert set(by_slug)==seen
        text=re.sub(r'(<span id="visible-count">)\d+(</span>)',lambda m:f'{m[1]}{len(seen)}{m[2]}',text)
        text='\n'.join(line.rstrip() for line in text.splitlines())+'\n'
        path.write_text(text,encoding='utf-8')


def main():
    assets=SITE/'img/projects'
    assets.mkdir(parents=True,exist_ok=True)
    for p in PROJECTS:
        (assets/f"{p['slug']}.svg").write_text(diagram(p),encoding='utf-8')
        for lang in ('zh','en'):
            path=SITE/('en' if lang=='en' else '')/'projects'/p['slug']
            path.mkdir(parents=True,exist_ok=True)
            (path/'index.html').write_text(render(p,lang),encoding='utf-8')
    update_home()
    print(f'Rendered {len(PROJECTS)*2} project pages and {len(PROJECTS)} architecture diagrams.')


if __name__=='__main__':
    main()
