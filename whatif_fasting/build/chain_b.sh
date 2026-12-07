set -e
export WHATIF_ROOT=$PWD HF_HUB_OFFLINE=1
python3 ../whatif_ai_jobs/docs.py > build/docs.log 2>&1
python3 ../whatif_ai_jobs/docs.py --thumb assets/images/fridge_0.jpg >> build/docs.log 2>&1
python3 ../whatif_ai_jobs/render.py --workers 4 > build/render.log 2>&1
python3 ../whatif_ai_jobs/qa.py > build/qa.log 2>&1
mkdir -p output
ffmpeg -y -v error -i final_video.mp4 -c:v libx264 -preset medium -b:v 1300k -maxrate 2000k -bufsize 4000k -pix_fmt yuv420p -profile:v high -c:a aac -b:a 128k -movflags +faststart output/video_1080p.mp4
python3 ../whatif_ai_jobs/voice_check.py > build/voice_check.log 2>&1 || true
echo ALL_DONE
