set -e
export WHATIF_ROOT=$PWD HF_HUB_OFFLINE=1
python3 ../whatif_ai_jobs/voice.py vosk --speed 0.85 > build/voice.log 2>&1
END_HOLD=22 python3 ../whatif_ai_jobs/align.py > build/align.log 2>&1
echo VOICE_ALIGN_DONE
