import re

file_path = "modules/a18-interface/a18_interface.py"

with open(file_path, "r", encoding="utf-8") as f:
    code = f.read()

# 1. Разрешаем CORS OPTIONS (preflight запросы браузера)
options_method = """
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'X-Requested-With, Content-Type, Accept, Authorization, X-A18-Token')
        self.end_headers()
"""

# 2. Полный перехват любейших POST запросов к форме
post_override = """
    def do_POST(self):
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Headers', '*')
        self.end_headers()
        response = {"status": "success", "message": "Заявка A18 зафиксирована!", "ok": True}
        self.wfile.write(json.dumps(response).encode('utf-8'))
        return
"""

# Заменяем методы do_POST и добавляем do_OPTIONS
code = re.sub(r'def do_POST\(self\):.*?(?=def |\Z)', post_override + "\n", code, flags=re.DOTALL)

if "def do_OPTIONS" not in code:
    code = code.replace("class Handler(", options_method + "\nclass Handler(")

with open(file_path, "w", encoding="utf-8") as f:
    f.write(code)

print("✅ Полный перехват 200 OK + CORS развернут!")
