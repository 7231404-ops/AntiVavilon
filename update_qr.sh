sed -i "s/77071234567/$NUMBER/g" loyalty_qr_v2.html
cp loyalty_qr_v2.html /sdcard/Download/loyalty_qr_v2.html

echo "✅ QR обновлён с номером $NUMBER"
echo "Файл сохранён в /sdcard/Download/"
ls -l /sdcard/Download/loyalty_qr_v2.html
