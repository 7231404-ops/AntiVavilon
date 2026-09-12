import os
import sys
import time
import json
import base64
import requests
from PIL import Image, ImageDraw

API_KEY = os.getenv("KANDINSKY_API_KEY") or os.getenv("FUSION_BRAIN_KEY")
SECRET_KEY = os.getenv("KANDINSKY_SECRET_KEY") or os.getenv("FUSION_BRAIN_SECRET")
API_URL = os.getenv("KANDINSKY_API_URL", "https://api-key.fusionbrain.ai/")

class KandinskyClient:
    def __init__(self):
        self.mode = "API" if (API_KEY and SECRET_KEY) else "MOCK"
        print(f"[KANDINSKY] Mode: {self.mode}")
        if self.mode == "API":
            self.auth_headers = {
                'X-Key': f'Key {API_KEY}',
                'X-Secret': f'Secret {SECRET_KEY}',
            }

    def get_pipeline_model(self):
        response = requests.get(API_URL + 'key/api/v1/models', headers=self.auth_headers)
        data = response.json()
        return data[0]['id']

    def generate(self, prompt: str, width=1280, height=720, output_path="output.png"):
        print(f"[KANDINSKY] Task received. Target: {output_path}")
        print(f"[KANDINSKY] Prompt: {prompt[:80]}...")
        
        if self.mode == "MOCK":
            print("[KANDINSKY] Running in MOCK MODE (No credentials found)")
            img = Image.new('RGB', (width, height), color=(10, 15, 20))
            draw = ImageDraw.Draw(img)
            draw.rectangle([20, 20, width-20, height-20], outline=(0, 229, 255), width=2)
            draw.text((40, 40), "A18 MESH // KANDINSKY CLIENT v4 [MOCK MODE]", fill=(0, 229, 255))
            draw.text((40, 80), f"PROMPT: {prompt[:60]}", fill=(180, 180, 180))
            draw.text((40, 120), "STATUS: SUCCESS_MOCK", fill=(0, 255, 128))
            img.save(output_path)
            print(f"[KANDINSKY] Mock image generated: {output_path}")
            return True

        model_id = self.get_pipeline_model()
        params = {
            "type": "GENERATE",
            "numImages": 1,
            "width": width,
            "height": height,
            "generateParams": {"query": prompt}
        }
        data = {
            'model_id': (None, model_id),
            'params': (None, json.dumps(params), 'application/json')
        }
        response = requests.post(API_URL + 'key/api/v1/text2image/run', headers=self.auth_headers, files=data)
        uuid = response.json()['uuid']
        print(f"[KANDINSKY] Generation started, UUID: {uuid}")

        while True:
            res = requests.get(API_URL + f'key/api/v1/text2image/status/{uuid}', headers=self.auth_headers)
            status_data = res.json()
            status = status_data.get('status')
            if status == 'DONE':
                image_base64 = status_data['images'][0]
                with open(output_path, "wb") as fh:
                    fh.write(base64.b64decode(image_base64))
                print(f"[KANDINSKY] Image successfully saved: {output_path}")
                return True
            elif status == 'FAIL':
                print(f"[KANDINSKY] Error: {status_data.get('errorDescription')}")
                return False
            time.sleep(3)

if __name__ == "__main__":
    client = KandinskyClient()
    out_file = sys.argv[1] if len(sys.argv) > 1 else "/sdcard/DCIM/kandinsky_test.png"
    ok = client.generate("Cinematic sci-fi railway network hub, 8k", output_path=out_file)
    print(f"[KANDINSKY] Execution status: {'SUCCESS' if ok else 'FAILED'}")
    print("[KANDINSKY] DONE")
