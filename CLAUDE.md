# Alam Visuals: notes for Claude

Reply to the owner in Hinglish (Roman Hindi), short and clear.

## Instagram account
- Handle: @alam_visuals143 (Professional, Digital creator). Display name currently "AV Editor".
- Brand name: **Alam Visuals** (owner chose to keep it).
- Niche: AI cinematic dark-mood character edits. Moody landscapes, one recognisable character, desi/Hindi audio, series format.
- Bio the owner liked (Option 2 style):
  ```
  🌑 Dark • Cinematic • AI Edits
  🎬 Har reel ek nayi kahani
  🔥 Naya part har hafte – Follow karo
  📩 Collab / Paid Edit – DM
  ```
- Followers at 29 Nov 2026: 3,546. 30-day views were 195 and net followers −33. Stories reach far more people than reels, so share each reel to Story 30–60 min after posting.
- Pani puri reel (25.7K views) worked best: a real person, an everyday desi scene.

## Best posting time (from Instagram Insights, phone time zone = GST/UAE)
- Most active: Saturday, Sunday, Monday, 6–9 pm GST.
- Main slot: **Saturday 5:45 PM GST = 7:15 PM IST**. Test slot: Sunday 3:15 PM GST = 4:45 PM IST.
- India time = UAE time + 1.5 h.

## DM and comment rules (owner's standing instructions)
- Check new DMs and comments, show who wrote what, and give **numbered drafts**, saying whether each goes in a **private DM** or a **public comment**.
- **Never send anything on my own.** Only when the owner says "Draft N bhejo": show that draft's final text and username, then call the send tool so the owner presses **Allow**.
- Don't alert about the same message twice. Notify on the phone only when something is new.
- DM replies are only possible within 24 h of the customer's last message. A private reply to a comment is possible within 7 days.

## Instagram connector limits (as of 29 Nov 2026)
- Permissions: basic, messages, comments only. **No Insights**, so I can't see followers or active times. Ask the owner for screenshots: Professional dashboard → Audience → Follower active times.
- Cannot post, schedule, edit captions or change the profile.
- `send_dm_reply` kept failing with `instagram_unavailable` for @gupt.aji551; reading works.
- Tool permission advice: read tools on "Always allow", send/reply/hide tools on "Always ask".

## Reel project: "Pehle parchhai, phir main" (`alam-visuals-reel/`)
- Look: sand-coloured wall in Abu Dhabi, low golden sun from camera-left, long shadow to the right. Outfit: burgundy jacket, white shirt, black jeans, white sneakers, silver chain bracelet. Preserve face shape, skin tone, beard and hairstyle; mouth closed.
- v1: `render.sh` + `editor.html` (published editor: https://claude.ai/artifact/9pLqyrGDqAbgJewpw8QKu4), 5 slots, straight cuts, title "Alam Visuals" in the last 1.5 s. Prompts in `prompts.md`.
- v2 (owner preferred): `beat-edit/beat_edit.py`. 21 cuts on the beats of the reference song (12.5 s), black and white, small white line plus big red Anton word, white-border inset frame at 3.1 s and 6.0 s, push-ins, "Alam Visuals" title at the end. 8 clips are named A-shadow, B-collar, C-sky, D-walk, E-details, F-face, G-hero, H-closeup. Swap in Veo clips with the same names to make it closer to the reference.
- Post the no-audio export and add the song in Instagram's Music, starting at 0:00.
- Owner's photos, song and exports are not committed (gitignored). Ask for them again in a new session.

## Ideas queue
- "Parchhai ka Sach" series: the shadow becomes a lion, then a wolf, eagle and cobra. One part every Saturday.
- "Parchhai mein Abba": an emotional father-shadow reel, made for shares.
