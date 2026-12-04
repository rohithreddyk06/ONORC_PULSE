# Publish this project to GitHub

The project has been prepared as a local Git repository package. A GitHub repository must first exist under the team's account. The connected GitHub integration can add files to an existing repository, but it did not expose a create-repository operation during this work.

## Recommended public repository

Repository name: `ONORC-PULSE`
Owner account: `kshitijraj1651`
Suggested URL: `https://github.com/kshitijraj1651/ONORC-PULSE`

The URL above is a suggested destination only; it is not a live repository until the team creates it.

## Option A: GitHub website

1. Sign in to GitHub as `kshitijraj1651`.
2. Open <https://github.com/new>.
3. Create a **Public** repository named `ONORC-PULSE`.
4. Do not initialise it with a README, license or .gitignore because those files are already in this folder.
5. From this project folder, run:

```bash
git init
git add .
git commit -m "Publish ONORC-PULSE final research package"
git branch -M main
git remote add origin https://github.com/kshitijraj1651/ONORC-PULSE.git
git push -u origin main
```

If Git says the remote already exists, inspect `git remote -v` before changing it.

## Option B: GitHub CLI

After creating the empty public repository on the website, run from this folder:

```bash
gh auth status
git init
git add .
git commit -m "Publish ONORC-PULSE final research package"
git branch -M main
git remote add origin https://github.com/kshitijraj1651/ONORC-PULSE.git
git push -u origin main
```

## Required before putting the URL in the report

- Open the repository in a private/incognito browser window while signed out.
- Check that README, source scripts, raw data, audit/provenance files, outputs and LaTeX source are publicly visible.
- Clone the repository into a fresh folder and run `pip install -r requirements.txt` and `python src/run_all.py`.
- Build the paper from `report/` with pdfLaTeX (two runs).
- If the raw source data cannot be redistributed, keep the source URL and transcription instructions, and confirm any institutional/data-use rules before publishing it.
- Insert the actual live URL in `report/main.tex`, recompile, and replace the local PDF with the compiled final version.

Do not claim the repository is published until these checks pass.
