# Personal documents

The rules for the CV and the theses. Read before changing or publishing them.

## The CV

The CV lives in the `cv` repo (`~/Documents/repos/cv`): a Deedy XeLaTeX template, fonts bundled repo-relative (`fonts/lato/`, `fonts/raleway/`), entry point `main.tex`. Overleaf is its editing home; the repo holds the history.

### Remotes

| Remote | Branch | Role |
|---|---|---|
| `origin` → GitHub | `main` | Durable history |
| `overleaf` → the Overleaf project | `main` | The live document |

### Flow

Changes reach `main` through a pull request. Before editing locally, start a feature branch and merge the Overleaf edits into it:

```bash
git fetch --all
git switch -c <branch> origin/main
git merge overleaf/main
```

After editing, commit, push the branch to `origin`, and open a pull request. Merge the PR with a merge commit. A squash or rebase merge drops the Overleaf commits from `main`, and Overleaf then rejects the push.

After the merge, update Overleaf from `main`:

```bash
git fetch origin
git push overleaf origin/main:main
```

If Overleaf rejects the push because the document changed in the meantime, repeat the flow with a new branch.

The histories were joined once with `--allow-unrelated-histories`; regular pulls need nothing special.

Overleaf git access authenticates with username `git` plus an Overleaf authentication token; macOS stores it in the keychain after the first interactive fetch. If a fetch fails with `could not read Password`, the token is not stored yet — the user must fetch once interactively; never ask for tokens in chat or commit them anywhere.

### Repo hygiene

The CV repo holds no extra files: every file in it must appear in the Overleaf project tree. Never commit build artifacts (PDFs, logs) into it.

### Publish to the website

The personal website (`jakobhavtorn.github.io`) serves the CV at `data/cv.pdf`. After a source change:

1. Compile locally (SKILL.md Step 3).
2. Verify the text (SKILL.md Step 4) — the new content is present, the previous edition's stale strings are gone.
3. Copy the PDF to the website repo's `data/cv.pdf` on a feature branch and open a pull request. Never push to the website's default branch directly.

## The theses

The PhD thesis (`phd-thesis`) and master's thesis (`master-thesis`) repos are plain LaTeX repositories — local compiles only, no Overleaf remote. The same compile and verify steps apply. Commit policy follows each repo's own conventions.
