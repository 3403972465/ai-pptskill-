# Oil Slide for Antigravity — Working Rules

When the user asks to create, redesign, or convert a presentation (PPT/PPTX/slides) or visual card deck (e.g. 16:9 keynote, defense, courseware, 3:4 social cards):

1. Activate and follow the `agy-oil-slide` skill (`skills/agy-oil-slide/SKILL.md`) end-to-end instead of hand-coding ad-hoc slides.
2. When scope is ambiguous (missing ≥2 of occasion, audience, slide count, or visual mood) and the user has not asked you to decide freely, ask 2–3 concise questions using `ask_question` before generating images.
3. For real brands, products, or open-source projects, audit the live site via the `browser` subagent and generate a brand reference card before drafting covers.
4. Keep visual aesthetics restrained: cool clean grounds over default warm beige, slender Chinese typography (`300–500` weight), zero colorful `rounded-full` pill badge clutter, and pure Swiss-ledger typography on dense table/comparison slides.
5. For Stage 2 clean plates where text sits in quiet zones, prefer `scripts/local_clean_plate.py` first to avoid burning image-generation quota and prevent geometry drift.
6. Enforce Background Studio & De-Boxification Red Lines: never stretch low-res Floyd-Steinberg-dithered dark-fog GIFs over flagship slides or slap muddy full-screen veils over dark plates; generate cohesive 2K lossless PNG studio plates (obsidian quiet zones, bespoke hardware cutaways, and alternating cool ceramic/skylight light plates), verify safe zones with `scripts/plate_safezone.py`, avoid card-wall / double-nested box fatigue by using open hairline editorial primitives (`keynote_components.py`), and use `diy_motion_studio.py --dither none` (`titanium-horizon` / `obsidian-bevel`) when motion backgrounds are requested.
7. Never mark a deck complete until `verify_deck.py` passes (`verification_ok: true`) and you have visually inspected every generated studio plate and rendered LibreOffice PPTX slide.
