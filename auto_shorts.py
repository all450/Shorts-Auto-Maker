print("🚀 [1단계] 프로그램 초기화 (Voice Safety Patch v35)...")

import os
# ==========================================
# 🚑 [Mac 네트워크 에러 방지]
# ==========================================
os.environ['GRPC_DNS_RESOLVER'] = 'native'

import time
import json
import random
import glob
import asyncio
import requests
import urllib.parse
import google.generativeai as genai
import yt_dlp
import edge_tts
from PIL import Image, ImageDraw, ImageFont

# ==============================================================================
# 🎬 라이브러리 임포트
# ==============================================================================
try:
    from moviepy import *
    from moviepy.audio.fx.MultiplyVolume import MultiplyVolume
    from gtts import gTTS
    print("✅ [2단계] 라이브러리 로드 성공")
except ImportError as e:
    print(f"❌ [오류] {e}")
    exit()

# ==========================================
# 🔑 [설정] API 키 (Gemini)
# ==========================================
GOOGLE_API_KEY = "AIzaSyDTgCWYqXx3dVPmJAyS8El1PTXn3fQt0do"  # 👈 본인 키 입력 필수!
genai.configure(api_key=GOOGLE_API_KEY)

# ==========================================
# 📂 [설정] 경로
# ==========================================
BASE_DIR = "/Users/Yuseok_Jung/Library/CloudStorage/GoogleDrive-cheongwoon.biz@gmail.com/내 드라이브/10. Contents Biz/10-00.Create"
MUSIC_DIR = os.path.join(BASE_DIR, "music")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

os.makedirs(MUSIC_DIR, exist_ok=True)
os.makedirs(ASSETS_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ==============================================================================
# ⭐ [핵심 수정] 목소리 안전 생성기 (Edge-TTS 실패 시 -> gTTS 자동 전환)
# ==============================================================================
async def try_edge_tts(text, filename):
    try:
        # 옵션 제거하고 가장 심플하게 호출 (에러 방지)
        communicate = edge_tts.Communicate(text, "ko-KR-InJoonNeural")
        await communicate.save(filename)
        return True
    except Exception as e:
        print(f"   ⚠️ Edge-TTS 실패 ({e})")
        return False

def create_voice_sync(text, filename):
    
    # 1차 시도: 리얼 성우 (Edge-TTS)
    # 기존 파일 삭제 (충돌 방지)
    if os.path.exists(filename):
        os.remove(filename)
        
    try:
        asyncio.run(try_edge_tts(text, filename))
        
        # 파일이 정상적으로 생겼는지 확인 (1KB 이상이어야 성공)
        if os.path.exists(filename) and os.path.getsize(filename) > 1000:
            return filename
    except:
        pass
        
    # 2차 시도: 구글 성우 (gTTS) - 최후의 수단
    print("   ⚠️ 리얼 성우 실패 -> 구글 성우(gTTS)로 대체합니다.")
    try:
        tts = gTTS(text=text, lang='ko')
        tts.save(filename)
        return filename
    except Exception as e:
        print(f"   ❌ 모든 목소리 생성 실패: {e}")
        return None


# ==============================================================================
# [모듈] 고화질 이미지 (Flux + Retry)
# ==============================================================================
class FluxGenerator:
    def generate_image(self, prompt, save_path):
        print(f"🎨 이미지 생성: {prompt[:15]}...")
        magic_prompt = f"vertical image, 9:16 aspect ratio, highly detailed, photorealistic, 8k, cinematic lighting, korean webtoon style, {prompt}"
        encoded_prompt = urllib.parse.quote(magic_prompt)
        
        for i in range(4):
            try:
                seed = random.randint(1, 999999)
                url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1080&height=1920&model=flux&seed={seed}&nologo=true"
                response = requests.get(url, timeout=45)
                if response.status_code == 200 and len(response.content) > 1024:
                    with open(save_path, 'wb') as f:
                        f.write(response.content)
                    print("   ✅ 생성 성공!")
                    return save_path
            except:
                time.sleep(1)
        return self.create_fallback(prompt, save_path)

    def create_fallback(self, prompt, save_path):
        img = Image.new('RGB', (1080, 1920), color=(30, 30, 30))
        d = ImageDraw.Draw(img)
        d.text((100, 900), "Image Error", fill='white')
        img.save(save_path)
        return save_path

image_gen = FluxGenerator()


# ==============================================================================
# [모듈] Gemini 대본 & 모델 자동 탐색
# ==============================================================================
def get_model():
    try:
        for m in genai.list_models():
            if 'flash' in m.name and 'generateContent' in m.supported_generation_methods:
                return genai.GenerativeModel(m.name)
        return genai.GenerativeModel('gemini-pro')
    except: return genai.GenerativeModel('gemini-pro')

def create_plan(keyword):
    print(f"🧠 [Gemini] '{keyword}' 주제로 대본 작성 중...")
    model = get_model()
    
    prompt = f"""
    당신은 한국의 인기 쇼츠 유튜버입니다. 주제: '{keyword}'
    
    [작성 규칙]
    1. **장면 수:** **총 6개~8개**의 장면으로 쪼개서 속도감 있게 구성하세요.
    2. **내용:** 한국인이 공감할 수 있는 현실적인 에피소드.
    3. **말투:** 친구에게 말하듯 자연스러운 반말. (남성 화자 기준)
    4. **이미지:** 상황 묘사 (영어).

    [출력 포맷 (JSON Only)]
    {{
        "title": "영상 제목",
        "scenes": [
            {{"script": "대사 (짧게)", "image_prompt": "English visual description", "duration": 3}},
            {{"script": "대사 (짧게)", "image_prompt": "English visual description", "duration": 3}},
            {{"script": "대사 (짧게)", "image_prompt": "English visual description", "duration": 3}},
            {{"script": "대사 (짧게)", "image_prompt": "English visual description", "duration": 3}},
            {{"script": "대사 (짧게)", "image_prompt": "English visual description", "duration": 3}},
            {{"script": "대사 (짧게)", "image_prompt": "English visual description", "duration": 3}}
        ]
    }}
    """
    try:
        res = model.generate_content(prompt)
        text = res.text.replace("```json", "").replace("```", "").strip()
        return json.loads(text)
    except Exception as e:
        print(f"❌ 기획 오류: {e}")
        return None


# ==============================================================================
# [모듈] 편집 디테일
# ==============================================================================
def create_subtitle(text, duration):
    font_name = "AppleGothic"
    txt_clip = TextClip(
        font=font_name,
        text=text,
        font_size=50,
        color='yellow',
        stroke_color='black',
        stroke_width=2,
        method='caption',
        size=(850, None),
        text_align='center'
    ).with_duration(duration).with_position(('center', 0.75))
    return txt_clip

def assemble_video(plan):
    print(f"\n🎬 [편집 시작] {plan['title']}")
    clips = []
    
    music_files = glob.glob(os.path.join(MUSIC_DIR, "*.mp3"))
    bgm_path = random.choice(music_files) if music_files else None
    
    try:
        for i, scene in enumerate(plan['scenes']):
            print(f"   ├ 장면 {i+1}/{len(plan['scenes'])} 제작...")
            
            img_path = os.path.join(ASSETS_DIR, f"scene_{i}.png")
            voice_path = os.path.join(ASSETS_DIR, f"voice_{i}.mp3")
            
            # 1. 이미지 생성
            image_gen.generate_image(scene['image_prompt'], img_path)
            
            # 2. 목소리 생성 (실패 시 gTTS 자동 전환)
            if not create_voice_sync(scene['script'], voice_path):
                print("   ❌ 목소리 생성 최종 실패. 건너뜁니다.")
                continue # 이 장면 건너뜀
            
            # 3. 클립 생성
            audio_clip = AudioFileClip(voice_path)
            duration = audio_clip.duration + 0.5 
            
            base_img = ImageClip(img_path).with_duration(duration)
            moving_img = base_img.with_effects([vfx.Resize(lambda t: 1 + 0.02 * t)])
            
            sub_clip = create_subtitle(scene['script'], duration)
            combined = CompositeVideoClip([moving_img, sub_clip]).with_audio(audio_clip)
            clips.append(combined)
            
        final_video = concatenate_videoclips(clips)
        
        if bgm_path:
            print(f"   🎵 BGM: {os.path.basename(bgm_path)}")
            bgm_clip = AudioFileClip(bgm_path)
            if bgm_clip.duration < final_video.duration:
                bgm_clip = bgm_clip.with_effects([vfx.Loop(duration=final_video.duration)])
            else:
                bgm_clip = bgm_clip.subclipped(0, final_video.duration)
            
            bgm_clip = bgm_clip.with_effects([MultiplyVolume(0.15)])
            final_video.audio = CompositeAudioClip([final_video.audio, bgm_clip])
            
        output_path = os.path.join(OUTPUT_DIR, f"UltimateShorts_{int(time.time())}.mp4")
        print("💾 렌더링 중...")
        
        final_video.write_videofile(output_path, fps=24, codec='libx264', audio_codec='aac', logger=None)
        print(f"\n✨ 영상 완성: {output_path}")
        os.system(f"open '{OUTPUT_DIR}'")
        
    except Exception as e:
        print(f"❌ 편집 오류: {e}")
        import traceback
        traceback.print_exc()

# ==========================================
# 실행
# ==========================================
if __name__ == "__main__":
    keyword = input("\n🎤 주제 입력 (예: 월요병, 다이어트 실패): ")
    if keyword:
        plan = create_plan(keyword)
        if plan: assemble_video(plan)