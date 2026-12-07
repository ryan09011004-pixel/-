---
name: yt-dlp
description: Download videos/audio/subtitles/thumbnails from YouTube and 1000+ sites with yt-dlp, for sourcing clips for YouTube Shorts/Reels editing. Use for "다운로드", "영상 받아줘", "download video/audio", "자막 추출", "클립 따기".
---
# yt-dlp
Installed via `pip install -U yt-dlp` (ffmpeg required for merging).
- Best mp4: `yt-dlp -f "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b" -o "%(title)s.%(ext)s" URL`
- Audio only: `yt-dlp -x --audio-format mp3 URL`
- Subtitles: `yt-dlp --write-subs --write-auto-subs --sub-langs "ko,en" --skip-download URL`
- Section clip: `yt-dlp --download-sections "*00:01:10-00:01:40" --force-keyframes-at-cuts URL`
- Metadata: `yt-dlp -J --skip-download URL`
Only download content the user owns or has rights to use.
