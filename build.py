"""Generate an accessible static homepage from content.json, using Python's standard library."""
import json
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent


def e(value):
    return escape(str(value), quote=True)


def url(value):
    value = str(value).strip()
    scheme = urlsplit(value).scheme.lower()
    if value.startswith('//') or scheme not in ('', 'http', 'https', 'mailto'):
        raise ValueError(f'Unsupported URL: {value}')
    return e(value)


def link(href, label, cls=''):
    external = ' target="_blank" rel="noopener noreferrer"' if str(href).startswith(('https://', 'http://')) else ''
    return f'<a class="{cls}" href="{url(href)}"{external}>{e(label)}</a>'


def section(key, title, subtitle, body):
    caption = f'<span>{subtitle}</span>' if subtitle else ""
    return f'<section id="{key}" class="section"><div class="section-heading"><h2>{title}</h2>{caption}</div>{body}</section>'


def pending(title, text):
    return f'<div class="pending"><span class="pending-label">CONTENT TO FOLLOW</span><h3>{title}</h3><p>{text}</p></div>'


def main():
    d = json.loads((ROOT / 'content.json').read_text(encoding='utf-8'))
    draft = d.get('draft', False)
    name = e(d['name'])
    institutions = d.get('institutions', {})
    def linked_lab(text):
        lab_name = d.get('jointAffiliation', '')
        lab_url = d.get('jointAffiliationUrl', '')
        if lab_name and lab_url:
            return link(lab_url, lab_name).join(e(part) for part in str(text).split(lab_name))
        return e(text)
    contact = [link(d['github'], 'GitHub ↗', 'contact-link')]
    for key, label in [('email', 'Email ↗'), ('scholar', 'Google Scholar ↗'), ('cv', 'Curriculum vitae ↗')]:
        if d.get(key):
            contact.append(link('mailto:' + d[key] if key == 'email' else d[key], label, 'contact-link'))
    meta = ''.join(f'<p>{link(d["affiliationUrl"], d[k]) if k == "affiliation" and d.get("affiliationUrl") else linked_lab(d[k])}</p>' for k in ['role', 'affiliation', 'jointAffiliation', 'location'] if d.get(k))
    about_paragraphs = [f'<p>{linked_lab(p)}</p>' for p in d.get('about', [])]
    if d.get('advisors'):
        advisors = []
        for advisor in d['advisors']:
            label = 'Prof. ' + advisor['name']
            label = link(advisor['url'], label) if advisor.get('url') else e(label)
            if advisor.get('affiliation'):
                label += f' ({linked_lab(advisor["affiliation"])})'
            advisors.append(label)
        advisor_text = (', '.join(advisors[:-1]) + ', and ' + advisors[-1]) if len(advisors) > 2 else ' and '.join(advisors)
        about_paragraphs.insert(1, f'<p>I am advised by {advisor_text}.</p>')
    about = ''.join(about_paragraphs)
    if not about:
        about = '<p class="intro">Hello, I’m ' + name + '.</p><p>You can find me on ' + link(d['github'], 'GitHub as @' + d['handle']) + '.</p>'
        if draft:
            about += '<p class="draft-note">个人简介待补充：你的学校、当前身份，以及希望探索的研究问题。</p>'
    if d.get('interests'):
        about += '<p class="research-inline"><strong>Research interests:</strong> ' + e(', '.join(d['interests'])) + '.</p>'
    body = f'<section id="about" class="section introduction"><div class="prose">{about}</div></section>'
    sections = [('about', 'About')]
    for key, title, data_key in [('education', 'Education', 'education'), ('publication', 'Publication', 'publications'), ('experience', 'Experience', 'experience'), ('project', 'Project', 'projects'), ('honor', 'Honor', 'awards'), ('blog', 'Blog', 'blog')]:
        entries = d.get(data_key, [])
        content = ''
        if key in ('education', 'experience'):
            items = ''
            for x in entries:
                organization = e(x.get('organization', ''))
                institution = institutions.get(x.get('institution'))
                if institution and x.get('organization', '').startswith(institution['name']):
                    organization = link(institution['url'], institution['name']) + e(x['organization'][len(institution['name']):])
                date = f'<time>{e(x["date"])}</time>' if x.get('date') else ''
                items += f'<li><div class="entry-content"><h4>{e(x["title"])}</h4><p>{organization}</p><p class="muted">{linked_lab(x.get("description", ""))}</p></div>{date}</li>'
            if items:
                content = f'<ul class="timeline background-list">{items}</ul>'
        elif key in ('publication', 'project'):
            for x in entries:
                media = ''
                if x.get('video'):
                    poster = f' poster="{url(x["poster"])}"' if x.get('poster') else ''
                    media = f'<video class="work-media" src="{url(x["video"])}"{poster} autoplay loop muted playsinline preload="metadata" aria-label="{e(x.get("imageAlt", x["title"]))}"></video>'
                elif x.get('image'):
                    media = f'<img class="work-media work-image" src="{url(x["image"])}" alt="{e(x.get("imageAlt", x["title"]))}" loading="lazy" width="240" height="160">'
                if media and x.get('links', {}).get('Project Page'):
                    media = f'<a class="work-media-link" href="{url(x["links"]["Project Page"])}" target="_blank" rel="noopener noreferrer" aria-label="{e(x["title"])} project page">{media}</a>'
                links = ''.join(link(v, k, 'work-link') for k, v in x.get('links', {}).items() if v)
                authors = ''
                if x.get('authors'):
                    self_name = d['name']
                    authors_html = f'<strong>{e(self_name)}</strong>'.join(e(part) for part in str(x['authors']).split(self_name))
                    authors = f'<p class="authors">{authors_html}</p>'
                venue = f'<p class="venue">{e(x["venue"])}</p>' if x.get('venue') else ''
                abstract = f'<details><summary>Abstract</summary><p>{e(x["abstract"])}</p></details>' if x.get('abstract') else ''
                year = f'<span class="work-type">{e(x["year"])}</span>' if x.get('year') else ''
                content += f'<article class="work {"has-image" if media else ""}">{media}<div>{year}<h3>{e(x["title"])}</h3>{authors}{venue}<p>{e(x.get("description", ""))}</p><div class="work-links">{links}</div>{abstract}</div></article>'
        elif key == 'honor':
            items = ''
            for x in entries:
                original = f' title="{e(x["originalName"])}"' if x.get('originalName') else ''
                role = f' <span class="muted">({e(x["role"])})</span>' if x.get('role') else ''
                items += f'<li><div><strong>{e(x["title"])}</strong>, <span{original}>{e(x.get("organization", ""))}</span>{role}</div><time>{e(x.get("date", ""))}</time></li>'
            if items:
                content = f'<ul class="honors-list">{items}</ul>'
        else:
            for x in entries:
                heading = link(x['url'], x['title']) if x.get('url') else e(x['title'])
                date = f'<time>{e(x["date"])}</time>' if x.get('date') else ''
                content += f'<article class="blog-entry">{date}<h3>{heading}</h3><p>{e(x.get("description", ""))}</p></article>'
        if not content:
            if not d.get('showEmptyWork', False):
                continue
            content = '<p class="section-empty">Updates to follow.</p>'
        body += section(key, title, '', content)
        sections.append((key, title))
    nav = ''.join(f'<a href="#{key}">{label}</a>' for key, label in sections)
    native = f'<span class="native-name">{e(d["nativeName"])}</span>' if d.get('nativeName') else ''
    banner = '<div class="draft-banner"><div><strong>预览草稿</strong><span>布局已就绪，个人学术资料待补充。</span></div><span class="draft-tag">DRAFT</span></div>' if draft else ''
    robots = '<meta name="robots" content="noindex, nofollow">' if draft else ''
    description = f'{d["name"]} — academic homepage.'
    html = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{name} · Academic homepage</title>
  <meta name="description" content="{e(description)}">{robots}
  <meta name="color-scheme" content="light dark">
  <link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="assets/style.css">
  <script src="assets/theme.js"></script><script src="assets/main.js" defer></script>
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header"><div class="header-inner">
  <a class="wordmark" href="#main">{name}<span class="wordmark-dot">.</span></a>
  <div class="header-controls"><nav aria-label="Main navigation">{nav}</nav>
  <button class="theme-toggle" type="button" aria-label="Switch to dark theme" title="Switch theme"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M20.4 13.3A8.6 8.6 0 0 1 10.7 3.6a8.6 8.6 0 1 0 9.7 9.7Z"/></svg></button></div>
</div></header>
<div class="page-shell">{banner}<div class="layout">
<aside class="profile" aria-label="Profile">
  <div class="portrait-wrap"><img class="portrait" src="{url(d['avatar'])}" alt="{name} — GitHub avatar" width="240" height="240" fetchpriority="high"></div>
  <h1>{name}{native}</h1><p class="handle">@{e(d['handle'])}</p>
  <div class="profile-meta">{meta}</div>
  <div class="contact-links">{''.join(contact)}</div>
  <div class="profile-caption"><span>PERSONAL WEBSITE</span><span>Research &amp; ideas</span></div>
</aside>
<main id="main" tabindex="-1">{body}</main>
</div>
<footer><p>© {name}</p><a href="#main">Back to top ↑</a><p>Built for GitHub Pages</p></footer>
</div>
</body></html>'''
    (ROOT / 'index.html').write_text(html, encoding='utf-8')
    print(f'Built index.html — {len(sections)} sections; draft={draft}')


if __name__ == '__main__':
    main()
