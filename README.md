# FLOP testnet guide

Source for the unofficial FLOP testnet guide at https://flop-testnet-guide.vercel.app.
Official sources only; not affiliated with Flop Labs.

## Edit

- `guide.template.html` is the page. Edit text there.
- `FLOP-agent-runbook.md`, `FLOP-miner-runbook.md`, `FLOP-validator-runbook.md` are the runbooks embedded in the page.
- `og/card-v2.html` is the social card source; `og/flop-guide-card-v2.png` is its render.

## Build

```bash
python3 build.py
```

This writes `deploy/index.html` with the runbooks embedded and a "Last updated" stamp in CET, and copies the social card to `deploy/card-6.png`.

`deploy/` is what Vercel serves.
