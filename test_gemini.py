"""Chalane ka tareeka:  python3 test_gemini.py   (.env me GEMINI_API_KEY honi chahiye)
Har flash model ko ek chhota sawal bhejkar dekhta hai ki jawab kitne second me aata hai."""
import os, time, requests
from dotenv import load_dotenv
load_dotenv()
key = os.environ.get("GEMINI_API_KEY", "")
if not key:
    raise SystemExit("GEMINI_API_KEY .env me nahi mili.")
B = "https://generativelanguage.googleapis.com/v1beta"
r = requests.get(f"{B}/models", headers={"x-goog-api-key": key}, params={"pageSize": 100}, timeout=10)
print("ListModels status:", r.status_code)
r.raise_for_status()
models = [m["name"].split("/")[-1] for m in r.json().get("models", [])
          if "generateContent" in m.get("supportedGenerationMethods", [])]
flash = [m for m in models if "flash" in m and "image" not in m and "tts" not in m][:6]
print("Flash models:", flash)
for m in flash:
    t = time.time()
    try:
        g = requests.post(f"{B}/models/{m}:generateContent", headers={"x-goog-api-key": key, "Content-Type": "application/json"},
                          json={"contents": [{"parts": [{"text": "Give one tip to water tomato plants, in one sentence."}]}]}, timeout=30)
        print(f"{m}: status {g.status_code}, {time.time()-t:.1f}s")
    except Exception as e:
        print(f"{m}: FAILED after {time.time()-t:.1f}s ({type(e).__name__})")