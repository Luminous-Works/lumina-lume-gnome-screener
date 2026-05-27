# Lumina Lume — GNoME Phosphor Screener

**A computational screener for rare-earth-free persistent phosphor host materials, built on the Google DeepMind GNoME dataset via the Materials Project API.**

Developed by [Luminous Works LLC](https://luminousworks.io) as part of the Lumina Lume phosphorescent materials research program.

---

## What it does

The screener queries 45,608 thermodynamically stable inorganic materials from the GNoME dataset (DeepMind, 2023) and filters them for properties relevant to phosphorescent host design:

- **Target emission wavelength** — match the optical gap to your dopant's emission energy
- **Host band gap floor** — ensure the host can contain the activator's excited state without quenching
- **Thermodynamic stability** — filter to materials on the convex hull (E above hull = 0 eV)
- **Rare-earth-free** — compositional filter excluding lanthanide activators
- **Crystal system** — filter by symmetry class (cubic, tetragonal, etc.)

Results are paginated cards from the Materials Project database. Click any card for full detail: band gap, space group, site count, stability status, and a direct link to the Materials Project entry.

The left panel holds **lume presets** — saved target configurations for each material in the Lumina Lume stack, plus a watch render showing what the phosphor looks like on a dial.

---

## Lumina Lume stack

| Name | Host | Dopant | λ peak | Persistence | Status |
|---|---|---|---|---|---|
| Lumina Blue | ZrSiO₄ | V⁴⁺ + Bi³⁺ + V_O | 459 nm | 4.1 hr | Simulation complete |
| Latimer Amber | β-Zn₃(PO₄)₂ | Mn²⁺ | 596 nm | 8.2 hr | Simulation complete |
| LMGM Green | Li₂MgGeO₄ | Mn²⁺ (Td) | 525 nm | ~6 hr | NVIS Green A compliant |
| PANTERA | MgGeO₃ / Sr₂P₂O₇ | Mn²⁺ | 666 nm | 10.3 hr | NVIS Red compliant |

All compositions are non-rare-earth. NVIS compliance per MIL-STD-3009 (CIE 1976 UCS).

---

## Setup

### Requirements

- Python 3.8+
- A free [Materials Project API key](https://next.materialsproject.org/api)

### Install

```bash
git clone https://github.com/Luminous-Works/lumina-lume-gnome-screener.git
cd lumina-lume-gnome-screener

pip install requests

cp config.example.json config.json
# Edit config.json and paste your Materials Project API key
```

### Run

**Windows:**
```
start.bat
```

**macOS / Linux:**
```bash
python proxy.py
```

Then open `http://localhost:8181` in your browser.

---

## Architecture

```
index.html      Single-page dashboard (vanilla JS, no build step)
proxy.py        Local HTTP server — serves static files + proxies
                Materials Project API calls to bypass browser CORS
config.json     Your API key (gitignored — never committed)
```

The proxy accepts a Materials Project API key either from `config.json` (stored once, injected automatically) or from the browser UI (entered per-session). The browser header takes priority so you can override without editing the file.

---

## Science notes

**Why host band gap matters:** The activator dopant's excited state must sit *within* the host band gap to emit rather than thermally quench. For Mn²⁺ emitting at 525 nm (2.36 eV), the host needs Eg ≥ 2.48 eV with margin. The screener's `Host Eg floor` filter enforces this.

**Why tetrahedral vs. octahedral coordination determines color:** Mn²⁺ in weak tetrahedral crystal fields (Td symmetry) emits green (~520–540 nm). The same ion in strong octahedral fields (Oh) emits red/NIR (650–720 nm). Host selection determines which coordination geometry is available — this is the core design lever for Mn²⁺-based phosphors.

**On the GNoME dataset:** The 45,608 materials in this screener are those predicted stable by the GNoME graph neural network and validated against the Materials Project convex hull. "On convex hull" (E above hull = 0.000 eV) means thermodynamically stable at 0 K — a necessary but not sufficient condition for synthesizability.

---

## References

- Davies, D.W. et al. *Scaling deep learning for materials discovery.* Nature 624, 80–85 (2023). [DOI](https://doi.org/10.1038/s41586-023-06735-9)
- Jain, A. et al. *The Materials Project: A materials genome approach to accelerating materials innovation.* APL Materials 1, 011002 (2013).
- Blasse, G. & Grabmaier, B.C. *Luminescent Materials.* Springer-Verlag, 1994.
- MIL-STD-3009: *Lighting, Aircraft, Night Vision Imaging System (NVIS) Compatible.*

---

## License

MIT. Research data sourced from the Materials Project (CC BY 4.0) and the GNoME dataset (CC BY 4.0).

---

*Luminous Works LLC · Lumina Lume Research Program · 2026*
