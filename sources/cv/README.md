# Word CV source

Put the **public English** Word CV here as `cv_en.docx`. Do not put the private Italian CV here: this Hugo project is backed up in a public GitHub repository.

Run `make cv` to convert the Word file to `sources/cv/cv_en.md` for review. The importer removes configured headings from `import.yaml` and writes extracted images under `static/cv-media/`. Review and edit that Markdown for personal data and publication lists before using it. Then `make cv-apply` applies that exact reviewed draft to the live CV page while retaining its Hugo front matter; it does not re-convert the Word file.

Install Pandoc first (`brew install pandoc`). Publications should be maintained in the BibTeX sources under `sources/bib/`, not copied from the Word CV.