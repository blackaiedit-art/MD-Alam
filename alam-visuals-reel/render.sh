#!/usr/bin/env bash
# Alam Visuals - "Pehle parchhai, phir main" - 12.5s vertical 9:16 reel
# Straight cuts. Put finished images or Veo clips in media/ with the slot names below.
# Missing slots render as labelled placeholder cards.
# Usage:  ./render.sh            -> exports/alam-visuals_pehle-parchhai.mp4
#         MEDIA_DIR=/path ./render.sh
set -euo pipefail
cd "$(dirname "$0")"

# ---------- EDITABLE TITLE LAYER ----------
TITLE_TEXT="${TITLE_TEXT:-Alam Visuals}"
TITLE_SIZE="${TITLE_SIZE:-46}"          # px on a 1080x1920 frame
TITLE_X="${TITLE_X:-0.70}"              # centre of text, 0..1 of width (empty wall on the right)
TITLE_Y="${TITLE_Y:-0.44}"              # centre of text, 0..1 of height
TITLE_COLOR="${TITLE_COLOR:-0x2A1A12}"  # deep brown reads on the sand wall
TITLE_SHOW="${TITLE_SHOW:-1.5}"         # seconds before the end the title appears
TITLE_FADE="${TITLE_FADE:-0.3}"         # fade-in seconds (0 = hard on)
TITLE_FONT="${TITLE_FONT:-/usr/share/fonts/opentype/inter/Inter-Medium.otf}"

# ---------- AUDIO (optional) ----------
# Put the song in media/06-audio.(mp3|m4a|wav|mp4). AUDIO_OFFSET = seconds into the song to start.
AUDIO_OFFSET="${AUDIO_OFFSET:-0}"

MEDIA_DIR="${MEDIA_DIR:-media}"
OUT="${OUT:-exports/alam-visuals_pehle-parchhai.mp4}"
W=1080; H=1920; FPS=30

# name | duration | push-in amount (0 = locked) | label shown on a missing slot
SLOTS=(
  "01-shadow|2|0|Wall par sirf parchhai, haath collar ki taraf"
  "02-collar|2|0|Close-up: asli haath collar seedha karta hai"
  "03-shoe|2|0.05|Low angle: white sneaker, shadow ka kinara"
  "04-walk|3|0|Wide locked: pehle parchhai, phir main 2 steps"
  "05-portrait|3.5|0.08|Chest-up, face left, wall right + title"
)

TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
find_media() { for e in mp4 mov webm m4v png jpg jpeg webp; do [ -f "$MEDIA_DIR/$1.$e" ] && { echo "$MEDIA_DIR/$1.$e"; return; }; done; }

i=0; LIST="$TMP/list.txt"; : > "$LIST"; LAST=$(( ${#SLOTS[@]} - 1 ))
for s in "${SLOTS[@]}"; do
  IFS='|' read -r NAME DUR ZOOM LABEL <<< "$s"
  SRC="$(find_media "$NAME" || true)"
  FRAMES=$(awk "BEGIN{print int($DUR*$FPS+0.5)}")
  ZEXPR="1+$ZOOM*on/$FRAMES"
  BASE="scale=$((W*3/2)):$((H*3/2)):force_original_aspect_ratio=increase,crop=$((W*3/2)):$((H*3/2)),setsar=1,fps=$FPS,zoompan=z='$ZEXPR':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=${W}x${H}:fps=$FPS"
  TITLE=""
  if [ "$i" -eq "$LAST" ]; then
    T0=$(awk "BEGIN{print $DUR-$TITLE_SHOW}")
    if awk "BEGIN{exit !($TITLE_FADE>0)}"; then A="min(1\,(t-$T0)/$TITLE_FADE)"; else A="1"; fi
    TITLE=",drawtext=fontfile='$TITLE_FONT':text='$TITLE_TEXT':fontsize=$TITLE_SIZE:fontcolor=$TITLE_COLOR:x=w*$TITLE_X-text_w/2:y=h*$TITLE_Y-text_h/2:enable='gte(t\,$T0)':alpha='$A'"
  fi
  SEG="$TMP/seg$i.mp4"
  if [ -z "$SRC" ]; then
    echo "  [missing] $NAME -> placeholder"
    F=/usr/share/fonts/opentype/inter/Inter-SemiBold.otf
    ffmpeg -v error -y -f lavfi -i "color=c=0x1d1712:s=${W}x${H}:r=$FPS:d=$DUR" \
      -vf "drawtext=fontfile=$F:text='$NAME':fontsize=110:fontcolor=0xE8C9A0:x=(w-text_w)/2:y=h*0.40,drawtext=fontfile=$F:text='MEDIA MISSING - add image or Veo clip':fontsize=40:fontcolor=0xF2E6D6:x=(w-text_w)/2:y=h*0.48,drawtext=fontfile=$F:text='$LABEL':fontsize=34:fontcolor=0xB9A48A:x=(w-text_w)/2:y=h*0.53,drawtext=fontfile=$F:text='${DUR}s':fontsize=34:fontcolor=0xB9A48A:x=(w-text_w)/2:y=h*0.57$TITLE" \
      -c:v libx264 -pix_fmt yuv420p -r $FPS -an "$SEG"
  else
    echo "  [ok]      $NAME <- $SRC"
    case "$SRC" in
      *.png|*.jpg|*.jpeg|*.webp) IN=(-loop 1 -framerate $FPS -t "$DUR" -i "$SRC"); PRE="";;
      *) IN=(-i "$SRC"); PRE="tpad=stop_mode=clone:stop_duration=$DUR,";;
    esac
    ffmpeg -v error -y "${IN[@]}" -vf "${PRE}${BASE}${TITLE},trim=duration=$DUR,setpts=PTS-STARTPTS" \
      -frames:v "$FRAMES" -c:v libx264 -crf 17 -preset veryfast -pix_fmt yuv420p -r $FPS -an "$SEG"
  fi
  echo "file '$SEG'" >> "$LIST"; i=$((i+1))
done

mkdir -p "$(dirname "$OUT")"
AUD="$(for e in mp3 m4a wav aac mp4; do [ -f "$MEDIA_DIR/06-audio.$e" ] && echo "$MEDIA_DIR/06-audio.$e" && break; done || true)"
if [ -n "$AUD" ]; then
  echo "  [ok]      06-audio <- $AUD (offset ${AUDIO_OFFSET}s)"
  ffmpeg -v error -y -f concat -safe 0 -i "$LIST" -ss "$AUDIO_OFFSET" -i "$AUD" -map 0:v -map 1:a \
    -c:v copy -c:a aac -b:a 192k -af "afade=t=out:st=12.0:d=0.5" -t 12.5 -movflags +faststart "$OUT"
else
  echo "  [none]    06-audio (add the song in Instagram, or put media/06-audio.mp3 here)"
  ffmpeg -v error -y -f concat -safe 0 -i "$LIST" -c copy -t 12.5 -movflags +faststart "$OUT"
fi
echo "Done: $OUT  ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")s)"
