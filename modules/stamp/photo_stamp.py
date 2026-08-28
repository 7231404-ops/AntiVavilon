# Module: Crypto-Photo Stamp (A18-Stamp)
from PIL import Image, ImageDraw, ImageFont
import datetime, hashlib, os

def stamp_photo(image_path):
    if not os.path.exists(image_path):
        print(f"❌ Файл {image_path} не найден")
        return None
        
    img = Image.open(image_path)
    draw = ImageDraw.Draw(img)
    
    # Расчет SHA-256 оригинального снимка
    with open(image_path, 'rb') as f:
        sha_hash = hashlib.sha256(f.read()).hexdigest()[:16]
        
    dt = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    watermark = f"TCH-20 KOSTANAY | {dt} | SHA-256: {sha_hash}"
    
    # Отрисовка плашки
    draw.text((10, 10), watermark, fill='red')
    
    stamped_path = image_path.replace('.jpg', '_stamped.jpg')
    img.save(stamped_path)
    print(f"✅ Штамп успешно наложен: {stamped_path}")
    return stamped_path

if __name__ == "__main__":
    print("📸 Модуль штамповки фото A18 готов к интеграции в бот.")
