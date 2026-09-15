# Qingshan Li · Academic homepage

Static academic homepage for GitHub Pages. HTML, CSS and JavaScript with a Python standard-library content generator; no npm or Jekyll installation required.

## Edit and preview

1. Edit `content.json`.
2. Run `python build.py` to regenerate `index.html`.
3. Run `python -m http.server 4173 --bind 127.0.0.1`, then open http://127.0.0.1:4173/ .
4. Commit and push the updated source and generated HTML to deploy.

## Content

Introduction and inline research interests are followed by **Education → Publication → Experience → Project → Honor → Blog**. Empty sections remain visible for future updates.

- `about`: plain-text introduction paragraphs.
- `interests`: short research-interest strings.
- `advisors`: objects containing `name`, `affiliation`, and `url`, in display order.
- `jointAffiliationUrl`: joint institution website.
- `education` / `experience`: objects containing `date`, `title`, `organization`, `description`, and optional `institution` key for linked institution names. Dates appear on the right.
- `publications` / `projects`: objects containing `title`, `year`, `description`, optional `authors`, `venue`, `image`, `imageAlt`, `abstract`, and a `links` object mapping button labels to URLs.
- `awards`: objects containing `title`, `organization`, `date`, optional `role` and `originalName`.
- `blog`: objects containing `title`, `date`, `url`, and `description`.
- `email`, `scholar`, `cv`: optional contact links; blank values are hidden.
- `draft`: enables a draft banner and noindex metadata when true. Current content is configured for publication.

Institution logos are not displayed. Logo reference files and local planning documents are excluded from version control.

## GitHub Pages

Target repository: `RobotPeak/RobotPeak.github.io`.
Target website: https://robotpeak.github.io/ .

Publish from `main` / `(root)` under **Settings → Pages → Deploy from a branch**. The committed `index.html` is served directly; `.nojekyll` disables Jekyll processing.

Official instructions: https://docs.github.com/en/pages/quickstart

## Design references

Original implementation with structural inspiration from https://yifeiwang0618.github.io/ and https://noietch.github.io/ . Their biographical content and website code are not reused. Profile avatar is served from RobotPeak’s public GitHub profile.
