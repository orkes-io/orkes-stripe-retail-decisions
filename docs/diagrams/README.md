# Diagrams

| File | Design size | Exported PNG (2x) | Use |
|---|---|---|---|
| `architecture.png` / `.svg` | 892 × 760 | 1784 × 1520 | Main workflow steps and decision branches |
| `architecture-hero.png` / `.svg` | 900 × 471 | 1800 × 942 | Wide architecture overview (1.91:1) |
| `upgrade-proration-decision.png` / `.svg` | 892 × 176 | 1784 × 352 | Upgrade complaint, Stripe evidence, and the R09 decision |

Regenerate the SVGs and render the PNGs:

```bash
python3 docs/diagrams/build_architecture_diagram.py
CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"   # any SVG renderer works
"$CH" --headless=new --hide-scrollbars --user-data-dir="$(mktemp -d)" --force-device-scale-factor=2 \
  --window-size=892,760 --screenshot=docs/diagrams/architecture.png "file://$PWD/docs/diagrams/architecture.svg"
"$CH" --headless=new --hide-scrollbars --user-data-dir="$(mktemp -d)" --force-device-scale-factor=2 \
  --window-size=900,471 --screenshot=docs/diagrams/architecture-hero.png "file://$PWD/docs/diagrams/architecture-hero.svg"
"$CH" --headless=new --hide-scrollbars --user-data-dir="$(mktemp -d)" --force-device-scale-factor=2 \
  --window-size=892,176 --screenshot=docs/diagrams/upgrade-proration-decision.png "file://$PWD/docs/diagrams/upgrade-proration-decision.svg"
```
