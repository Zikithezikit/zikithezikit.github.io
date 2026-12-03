# _figures

One folder per post, named after the post's slug. Each holds the scripts that make that
post's figures and worked-example numbers:

- `make_figures.py`: writes charts and diagrams into `assets/images/<slug>/`.
- `*.drawio`: the source of each diagram. Open it in draw.io to change the drawing by hand.
- `toy.py` (optional): computes the by-hand example and prints the tables pasted into the post.

Jekyll does not publish this folder. Shared style: `tools/figures/blogstyle.py` for charts,
`tools/figures/sketch.py` for diagrams. The cover is a photo, saved as `assets/images/<slug>/cover.jpg`.
See the `post-figures` and `worked-example` skills in `.claude/skills/`.
