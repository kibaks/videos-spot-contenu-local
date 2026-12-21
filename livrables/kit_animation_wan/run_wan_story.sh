#!/usr/bin/env bash
# Anime les 6 photos de l'histoire « L'atelier de Grâce » avec Wan2.2 TI2V-5B (image -> vidéo).
# À exécuter sur le serveur GPU, dans l'installation Wan isolée (jamais dans l'environnement MuseTalk).
# Usage : bash run_wan_story.sh /chemin/vers/kit_animation_wan
set -euo pipefail
KIT="${1:?chemin du kit}"
WAN=/opt/academia-wan
OUT="$KIT/clips"; mkdir -p "$OUT"
cd "$WAN"; test -f models/config.json
while IFS=$'\t' read -r name prompt; do
  [ -z "$name" ] && continue
  [ -f "$OUT/$name.mp4" ] && { echo "déjà fait : $name"; continue; }
  echo "== $name"
  OMP_NUM_THREADS=8 .venv/bin/python generate.py \
    --task ti2v-5B --size '1280*704' --ckpt_dir models \
    --t5_cpu --offload_model True --convert_model_dtype \
    --frame_num 121 --sample_steps 50 --base_seed 77190 \
    --image "$KIT/images/$name.png" --prompt "$prompt" \
    --save_file "$OUT/$name.mp4"
done < "$KIT/prompts.tsv"
ls -la "$OUT"
