---
name: reels-playbook
description: YouTube Shorts / Reels editing playbook (from OpenMontage). Hook structure, pacing, safe zones, subtitles sync, b-roll, sound design, color, and the clip-factory flow for cutting long videos into short clips. Use for "릴스 편집", "쇼츠 만들기", "자막 싱크", "롱폼에서 클립 따기".
---
# Reels / Shorts playbook
Source: github.com/calesthio/OpenMontage (AGPL-3.0, see LICENSE file here).
Read the file you need:
- `ref/video-reference-analyst.md` — 참고 영상을 분석해 훅·구성·패턴을 뽑는 방법
- `ref/short-form.md` — specs, hooks, retention, safe zones (start here)
- `ref/video-editing.md`, `ref/broll-planning.md`, `ref/typography.md`
- `ref/subtitle-sync.md`, `ref/sound-design.md`, `ref/color-grading.md`, `ref/ffmpeg.md`
- `clip-factory/*.md` — stage-by-stage flow for turning long videos into clips (idea → script → edit → compose → publish)
Typical flow: yt-dlp (download) → watch (understand/transcript) → clip-factory plan → video-edit/ffmpeg (cut, captions, audio).
