set -e
export WHATIF_ROOT=$PWD HF_HUB_OFFLINE=1 RENDER_CRF=16
python3 ../whatif_ai_jobs/docs.py > build/docs.log 2>&1
python3 ../whatif_ai_jobs/docs.py --thumb assets/images/xmas_lights_0.jpg >> build/docs.log 2>&1
python3 ../whatif_ai_jobs/render.py --workers 4 > build/render.log 2>&1
python3 ../whatif_ai_jobs/qa.py > build/qa.log 2>&1
python3 build/encode.py > build/encode.log 2>&1
python3 ../whatif_ai_jobs/voice_check.py > build/voice_check.log 2>&1 || true
echo ALL_DONE
