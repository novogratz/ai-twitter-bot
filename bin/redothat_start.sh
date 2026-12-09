#!/bin/bash
# Written by the redothat session (2026-12-09), copied from its outils/depart.sh; read by faceswap._best_start.
# usage: redothat_start.sh <clip.mp4>   (REDOTHAT_REPO: the redothat clone, default ~/redothat-work/redothat)
# Prints one JSON line: redothat's own start verdict at 0 s (motifs_a_0) and `start`, the first second (at redothat's
# 480 px / 24 fps preparation) where its face floor holds: one face, at least 80% of the clip's best face, calm mouth,
# with at least 90 frames left after it. `start` null: no such frame, decline the clip. `start` > 0: append
# "#t=<start>" to the link; redothat reads it (debutDuLien) and fetches from there.
set -euo pipefail
IN="$1"
REPO="${REDOTHAT_REPO:-$HOME/redothat-work/redothat}"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
OUT="$TMP/prep.mp4"
ffmpeg -nostdin -v error -y -i "$IN" -vf "scale='if(lt(iw,ih),480,-2)':'if(lt(iw,ih),-2,480)',fps=24" -an -c:v libx264 -pix_fmt yuv420p -movflags +faststart "$OUT"
FR=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 "$OUT")
cd "$REPO"
uv run -q --script serveur/ports/visages_yunet.py source < "$OUT" > "$TMP/visages.json"
VISAGES="$TMP/visages.json" FRAMES="$FR" node --input-type=module -e "
import { readFileSync } from 'node:fs';
import { meilleurEchantillon, motifsDuDebut, passeLePlancher } from './serveur/coeur/workflow-viggle.mjs';
const e = JSON.parse(readFileSync(process.env.VISAGES, 'utf8'));
const frames = Number(process.env.FRAMES);
const meilleur = meilleurEchantillon(e);
const k = e.findIndex((x, i) => passeLePlancher(x, meilleur) && frames - 12 * i >= 90);
const start = k < 0 ? null : +(k * 12 / 24).toFixed(2);
console.log(JSON.stringify({ frames, samples: e.length, meilleur, motifs_a_0: motifsDuDebut(e), start,
  motifs_au_depart: k < 0 ? null : motifsDuDebut(e.slice(k)), taille_a_0: e[0]?.taille ?? 0, taille_au_depart: k < 0 ? null : e[k].taille }));
"
