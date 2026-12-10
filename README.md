# interactive-hardware-interfacing.github.io

The hub page for the organization, served at
https://interactive-hardware-interfacing.github.io/

One static file. Tools are listed from three arrays in the script at the
bottom of `index.html`: `wireless` (the numbered demo cards), `lab` and `sim`
(wide cards). To add a tool, add an entry to the right one:

```js
{
  slug: 'repo-name',          // becomes …github.io/repo-name/ and the Source link
  name: 'Tool name',
  teaches: '<b>Headline.</b> One or two sentences.',   // HTML allowed
  hw: 'What you plug in',
  nodemo: true,               // optional: hides the "demo mode" chip (no simulator)
  status: 'in testing',       // optional: a plain gray chip; delete when the tool is ready
}
```

Every card gets an **Open ▶** button (the project site) and a **Source**
button. The terminal in the hero cycles through the `sessions` array below
them; keep those lines close to what the tools really print.

## Publishing

Settings → Pages → Source: *Deploy from a branch*, branch `main`, folder `/ (root)`.

## Checks

`.github/workflows/check.yml` runs `python tests/page_test.py` on every push:
the page in headless Chrome, every demo card with an Open link, fonts from
`fonts/`, and no script errors or requests to another site.

## Conventions for tool repos

- One tool per repository, one `index.html` at the root (or under `docs/`).
- Relative asset paths only — project sites are served under a subpath.
- A plain-text serial protocol documented in a `PROTOCOL.md`.
- A demo mode that works with no hardware attached.
- Say on the page that Chrome or Edge is required for the hardware link.
- No third-party requests: fonts are self-hosted in `fonts/` (copy the folder
  from any demo and link `fonts/fonts.css`).
- A `tests/` folder and `.github/workflows/check.yml` (static checks, the
  firmware on a simulated radio where there is one, the page in Chrome).
