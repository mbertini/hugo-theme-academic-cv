# Marco Bertini Academic Website

This is the Hugo site repository. It keeps the HugoBlox template dependencies separate from the site's own content, source files, generated publications, and publishing tools so template updates do not overwrite personal material.

## Repository layout

| Path | Purpose | Editing rule |
|---|---|---|
| `go.mod`, `go.sum`, `.github/`, `package.json`, `pnpm-lock.yaml`, `.npmrc`, `hugoblox.yaml` | HugoBlox modules and template tooling; `.npmrc` keeps Hugo's Tailwind CLI compatible with pnpm | Update deliberately; compare starter-template changes before copying them |
| `config/`, `content/`, `data/`, `assets/`, `static/`, `layouts/` | Site settings, hand-written pages, profile, styling, files and local shortcodes | Your site; edit here |
| `sources/bib/` | BibTeX source files | Edit these instead of generated publication pages |
| `sources/publication_overrides.yaml` | Hand-curated metadata keyed by BibTeX ID | Add tags, slugs, featured status, links, summaries, and other metadata here |
| `sources/cv/` | Public English Word CV and import rules | Do not put private CV material here |
| `scripts/`, `Makefile` | Import, build, and lab-upload commands | Project automation |
| `_generated/publications/` | Publication pages generated from BibTeX | Never edit by hand; re-import replaces this directory's contents |
| `public/`, `resources/`, `node_modules/`, `.venv/` | Build output and local dependencies | Generated/ignored; do not commit |

The original `../CV/` and `../scripts/` folders are left outside this repository as backups. The Italian CV contains private details and must not be copied here. Only the seven `.bib` source files were copied into `sources/bib/`.

## One-time setup

Use the Hugo version pinned in `hugoblox.yaml` (`0.170.1`), Node.js, and pnpm. Install the Python tools for the publication importer:

```bash
# From the academic-cv/ repository root:
python3 -m venv .venv
.venv/bin/python -m pip install -r scripts/requirements.txt
pnpm install
```

Pandoc is optional unless importing a Word CV (`brew install pandoc`). If the site is cloned elsewhere, run commands from its root; the Python import scripts also resolve their default paths relative to this repository.

## Updating publications from BibTeX

1. Edit or add `.bib` files under `sources/bib/`. Use unique BibTeX IDs across all files and include `year`, `month` (when known), `doi`, `url`, and `keywords` where possible.
2. Put site-specific metadata in `sources/publication_overrides.yaml`, keyed by the exact BibTeX ID. The importer also applies source-file defaults from `scripts/import_publications.yaml` (for example, editorial and outreach categories).
3. Generate the pages:

   ```bash
   make pubs
   ```

4. Review the changes, especially publication types, titles/author names, and tags:

   ```bash
   git status --short
   git diff --stat -- _generated/publications sources
   ```

   `make pubs` regenerates the directory, so edits made directly inside `_generated/publications/` will be replaced. The `Dissemination` tag on `bioarch-2025` and the distinct slug for the `mtap-2016` editorial are examples of metadata kept in the overrides file.

## Updating the CV from Word

Only use a **public English** Word document. Put it at `sources/cv/cv_en.docx`; never copy the private Italian CV from `../CV/` into this public repository. Update `sources/cv/import.yaml` if the Word document uses different headings for personal data or its publication list. The importer drops matching sections and configured `drop_lines`, but a human privacy review is still required.

Create a Markdown draft and extract images:

```bash
make cv
```

Review and edit `sources/cv/cv_en.md` carefully. Remove any remaining private details, remove/rewrite publication material (the authoritative list comes from BibTeX), and make any necessary corrections. Then, only after review, apply that exact draft to the body of the live CV page while retaining its front matter:

```bash
make cv-apply
```

The importer copies extracted media into `static/cv-media/`. Review the site with `make preview` and inspect the resulting CV page before publishing.

## Preview and static build

```bash
make preview
make build
```

`make build` uses the production configuration in `config/production/hugo.yaml` (currently `https://www.micc.unifi.it/bertini/`), runs Hugo with minification, garbage collection and stale-output cleanup, and creates the Pagefind index. GitHub Actions runs this same build on pushes to `main`, pull requests targeting `main`, and manual runs. The check uses the Hugo version pinned in `hugoblox.yaml` and the pnpm version declared in `package.json`, then verifies the homepage, publication output, production URL, and Pagefind index. It does not upload an artifact or deploy the site.

This workflow only checks the build; it does not control repository-level GitHub Pages settings. If the lab server is the only intended host, disable GitHub Pages separately in the repository's **Settings → Pages**. For the lab upload, inspect `public/` after a successful build; it contains the complete static site.

## Uploading to the lab server

Ask lab IT for the public URL and an SSH/SFTP account plus the dedicated destination directory. Configure the local ignored file:

```bash
cp scripts/deploy.conf.example scripts/deploy.conf
```

Edit `scripts/deploy.conf` and set `DEPLOY_TARGET`, for example `user@server:/var/www/html/bertini/`. Then build and inspect the dry run:

```bash
make build
./scripts/deploy.sh --dry-run
```

Upload without deleting remote files using:

```bash
./scripts/deploy.sh --publish
```

Only add `--delete` if the remote directory is dedicated exclusively to this site: rsync will remove remote files that are not in `public/`. The deployment script requires an explicit `--publish`; without it, it is a dry run. Do not configure or use FTP credentials in the repository.

After upload, check the homepage CSS and images, the publications/CV pages, search, a missing-page URL, and the canonical URL. `public/` contains the contents to upload: its `index.html` should end up directly in the server's site directory.

## Updating the HugoBlox template

There are two different update streams:

1. **Theme modules:** `make update-theme` updates the module versions in `go.mod`/`go.sum`. Review the diff, run `make build`, and commit the tested change.
2. **Starter repository files:** compare upstream changes selectively rather than merging its full `content/` tree over your site. The `upstream` remote is configured; for example:

   ```bash
   git fetch upstream
   git diff HEAD upstream/main -- .github package.json pnpm-lock.yaml .npmrc hugoblox.yaml config/_default/module.yaml
   ```

   Copy or adapt only changes you have reviewed. Keep your site-specific configuration and all of `content/`, `data/`, `sources/`, `scripts/`, and `_generated/` intact. The custom Hugo mounts in `config/_default/module.yaml` make generated publications an independent input to the content tree.

## Normal update cycle

Edit the BibTeX or reviewed Word source → `make pubs` and/or `make cv` → inspect changes → `make preview` → `make build` → inspect the deploy dry run → upload with `--publish` → commit/push the source and generated pages for backup.