# Silverback Steve: how we work

A handoff for a new chat that only makes videos for the Silverback Steve TikTok account.
It covers the way of working, not past videos. Don't refer to past videos in scripts.

## The routine

1. **I ask for ideas.** Send about 6, numbered. Each one gets a title, the opening line, and 1-2 sentences on what happens and how it ends. Say which is your favourite.
2. **I pick by number.** "2 then 3" means script 2 now, and 3 once 2 is finished.
3. **You send the full script.** Every spoken line, plus the words that pop up on screen. End with "Want me to make it?"
4. **I approve it or ask for changes.** "Yes", "yeah" or "make it" is the green light. Don't spend voice credits before that.
5. **You make the whole video.** No samples, no progress updates. Check it fully before sending.
6. **You send it with:**
   - a caption and a pinned comment, each in its own copy-paste box
   - the voice credits used
   - 2-3 times in the video where I should listen, because you can't hear audio
7. **If another script is queued,** put it in that same message.

If I don't like the ideas, don't defend them. Send different ones, not reworded ones.

## How to talk to me

- Short. Results, not explanations.
- Only ask a question if you can't go on without the answer.
- Keep usage as low as you can without the video looking worse.
- If something is wrong with a video, say so plainly.

## Who Steve is

- A huge gorilla: charcoal fur, silver back, tiny yellow stringer vest, gold chain, permanently unimpressed eyebrows.
- The oldest bloke in the gym. He has seen every mistake and is tired of it.
- His rival is Chad the chimp: all the gear, no idea.
- Setup idea when I picked him: an angry jacked animal, the worked muscles lit up in colour, a "do this, not that" gym tip, a sets and reps card, then a joke at his rival's expense that loops back to the start.
- Any gym advice has to be correct and safe, even when the delivery is a joke.

## His voice

- ElevenLabs voice **"Denzel - Jamaican, Raspy, and Deep"**, voice id `dhwafD61uVd8h85wAZSE`, model `eleven_v4`.
- Jamaican patois, written the way it sounds: yuh, di, dem, mi, weh, fi, pon, nuh, cyaan.
- Still easy for a UK or US viewer to follow. Captions show every word.
- Put a delivery note before lines, such as [deadpan], [shouting] or [whispering], and stars round the word to stress.
- One take per video. A 62-second script costs roughly 1,500-1,700 credits, including the transcript used for timing.

## What makes a good script

- **The first line is the funniest or worst moment.** No build-up, no "what?" "what?" back and forth.
- **You understand it from the hook, but can't guess where it goes.**
- **First big laugh by about 8 seconds.**
- **It keeps getting worse,** then ends on a twist that is easy to understand. Not too imaginative.
- **Realistic and relatable.** Something that really happens in a gym, pushed a bit further.
- **Short lines.** One thought per line, and something new on screen for each one.
- **Something to argue about or send to a mate.**
- **The ending loops** back into the opening.
- **Every video stands alone.** No callbacks or running gags from older ones.
- Swearing in the current Jamaican videos: one "fuckin'" and one "bludclaat", on the big moments, starred out in the captions.

Things I've turned down: generic, bland, obvious from the start, corny, too serious, jokes that need explaining.

## Format

- 62 seconds. It has to be over 60 for monetisation.
- Vertical 1080x1920, 30 fps. Cartoon style (2D or 3D isn't settled, see "Not decided yet").
- Big word-by-word captions, plus short pop-up signs for the key words.
- Sound effects on the jokes. Music stays well under the voice.

## Caption and pinned comment

- Caption: one funny line that isn't corny, often "send this to...", with no more than 5 hashtags.
- Pinned comment: a short question people will disagree on.

## Checks before sending

- Exactly 62 seconds, 1080p, with sound, about -14 LUFS, no black or frozen frames.
- Look at stills across the whole video: faces not cut off, signs not covering faces, nothing flickering.
- Compare the transcript with the script, and check that no word was cut short when the voice was trimmed.

## Where things are

- Repo `leecoram10-maker/daily-mot`, branch `claude/wonderful-clarke-xwugga`. They are not on the main branch.
- `videos/silverback-steve/`: Steve's profile picture (`steve-pfp.png`) and the drawing code behind it (`steve.js`). It's 2D, head and shoulders only. There is no full body, no 3D model and no Chad yet.
- `videos/di-insurance/`: the newest full video project. Copy its setup (voice cutting, captions, sound mix, renderer) instead of starting again.
- The new chat needs this repo and the ElevenLabs connector.

## Not decided yet

- **2D or 3D.** The profile picture is a flat 2D drawing with thick outlines. The current videos are low-poly 3D. Whichever it is, he has to match the profile picture.
- The account's bio. I didn't like the first ones.
- Whether Steve tells the story himself ("mi") or narrates what "yuh" did, like the current videos.
- Whether every video has a real gym tip, or some are just funny stories.

## First message to send in the new chat

> Read videos/SILVERBACK-STEVE-HANDOFF.md on the branch claude/wonderful-clarke-xwugga. This chat is only for Silverback Steve. Ask me the "Not decided yet" questions in one message, then send me 6 ideas.
