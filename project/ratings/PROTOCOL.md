# Rating session protocol

Same for every rater, so that differences come from people and not from the setup.
(Write it up in the paper's method section.)

## Setup (before the rater sits down)
- Laptop: the same one for every session, **plugged in** (some laptops dim on battery).
- Display: brightness fixed at the same level every time (note the level: ____ ).
  Night mode / blue-light filter / auto-brightness / "adaptive color" **off**.
- Room: indoor, normal light, no direct sunlight or colored light on the screen.
- Start the study: double-click `project/run_study.bat`.

## With the rater
- Sit straight in front of the screen (laptop colors shift with viewing angle).
- Read the instructions on the start page together. Explain the rule:
  *pick the one closer in overall color; if both look far, pick the less far one;
  "can't tell" only when you would truly be guessing.*
- Let them look at the grey screen for about a minute before starting (adaptation).
- Don't watch over their shoulder or comment while they rate. About 15–20 minutes.

## Afterwards
- Check `project/ratings/<name>.jsonl` exists with 220 lines and a `<name>.profile.json`.
- Note anything unusual (interrupted, used glasses with tinted lenses, etc.) here:

| Rater | Date | Notes |
|---|---|---|
| izzat | 2026-12-09 | first session, before the protocol was written; t190 re-asked 2026-12-10 |
| anella | 2026-12-09 | first session, before the protocol was written |
| shafa | 2026-12-10 | designer, 6 y; fast rater (median 1.7 s) but consistent: 85% on repeats, fastest answers agree most with others |
| fathir | 2026-12-10 | photographer, 7 y; fast (median 1.5 s, 45 answers < 1 s); 80% on repeats; lowest agreement with others (62–66%), and his fastest answers agree least |
| reisya | 2026-12-10 | designer, 3 y; fastest rater (median 1.3 s); 75% on repeats; 68% agreement with others; fastest answers agree most |
