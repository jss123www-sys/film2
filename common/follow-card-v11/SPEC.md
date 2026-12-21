# Follow card v11: final spec (Levi 21.12.2026; button one solid colour, no rim, no highlight, only a slight dark shadow below)
Copied from the main project shared folder via the coordinator session. Replaces follow button v6 in BOTH lines. One overlay drawn in compose on top of the running video.

## Narration
- Spoken exactly: "כל יום מסבירים פה משהו חדש. תעקבו."
- Voice ElevenLabs "EILAI - FRIENDLY", eleven_v4. Record ONCE, STT-check, save as common/follow_line_v11.mp3; reuse, never re-record per video.
- Main narration pauses for the line; picture keeps running (no freeze, no blur). One-word captions hidden while the card is on screen.

## Placement
- Once per video, at 35-50% of length, at a sentence gap right after the first payoff. Never in the first 10 s, never last, never mid-explanation.
- Card duration = follow line length + 0.3 s (~2.2-2.6 s).

## Layout (1080x1920, px)
- Full-frame dim: black alpha 55.
- Panel 940x410, x0=70, y0=1140, radius 40, fill RGB(18,18,20) alpha 236. Drop shadow black alpha 160, offset 14 down, Gaussian blur 18.
- Avatar: the channel's real TikTok profile picture (the.dan.studio / goyalla.app). Circle 150, white ring 4. x = x0+W-60-150, y = y0+40.
- Badge on avatar: circle r=26 centred on the avatar's bottom. Before tap: red #FE2C55 with white "+" (arms 22, stroke 6). After: white with red check (stroke 6).
- Name "the.dan.studio", Rubik Bold 54, white, right-aligned 36 px left of avatar, centre y = y0+78.
- Sub-line "שאלות שכולם חשבו עליהן", Rubik Medium 36, RGB(200,200,205), right-aligned like the name, centre y = y0+140.
- Promise "כל יום מסבירים פה משהו חדש", Rubik Bold 48 (shrink to fit W-80), yellow #FFD60A, centred, centre y = y0+250. NO white line anywhere.
- Button 420x92, radius 16 (rounded rect like TikTok profile Follow, not a pill), centred, centre y = y0+345.
  - Before tap: solid red #FE2C55, "תעקבו" Rubik Bold 48 white. No gradient, highlight, rim or text shadow.
  - After tap: solid grey #3A3A3E, "עוקב". Same rules.
  - Only shading: soft dark shadow under the button: black alpha 140, inset 8 px from the sides, offset 4 px down (lift 6 normally, 2 while pressed, plus 4), Gaussian blur 8.
- Font: Rubik variable (Google Fonts, OFL), set_variation_by_name('Bold'/'Medium'); RTL via PIL with raqm.

## Timing (t=0 at card start; T_tap = start of the word "תעקבו", ~1.5-1.8 s)
- 0.00-0.25: card slides up 60 px + fades in (ease-out); dim fades in.
- 0.25-T_tap: hold; narrator says the line.
- T_tap: button scales to 93%, shadow tightens 0.12 s, then swaps to grey "עוקב"; badge swaps to check.
- T_tap+0.12 to end-0.30: hold followed state.
- Last 0.30: card fades out, slides down 30 px; dim fades out.

## Sounds (quiet, under narration)
- "pop" at 0.00, volume 0.55; soft UI "click" at T_tap, volume 0.70 (same files as v6).

## Gate before sending any video
- Card once, at 35-50%; shared narration file; press lands on "תעקבו"; solid-colour button with only the soft shadow; real profile picture; text spelled exactly as above.
- Profile picture not yet in film2: ask coordinator to send it encoded.
- follow_line_v11.mp3 recorded 21.12 (eleven_v4, EILAI, one take, 2.88 s; T_tap = 2.16 s, words in common/follow_line_v11_words.json). Avatar still missing (common/follow-card-v11/avatar.jpg).

## End line (Levi approved 21.12 02:29, every new video, both lines)
- In the LAST second of every video, on screen (and in the caption/description): "עוד N סרטונים כאלה בפרופיל", N = the real number of videos on the profile at upload time. The main chat fills N when scheduling; render the line with a placeholder/parameter so N can be set at compose time. Uploaded videos stay as they are.
