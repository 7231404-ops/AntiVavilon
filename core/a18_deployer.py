import os
import sys

def create_child_agent(agent_name):
    file_path = f"core/agents/{agent_name}_agent.py"
    os.makedirs("core/agents", exist_ok=True)
    
    code = f'''# Child Agent: {agent_name}
import time

print("🤖 [A18 CHILD AGENT: {agent_name}] Запущен и готов к автономной работе!")

def main():
    while True:
        # Логика дочернего агента
        time.sleep(3600)

if __name__ == "__main__":
    main()
'''
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(code)
    print(f"🧬 [A18 DEPLOYER] Дочерний агент '{agent_name}' успешно клонирован и развернут в {file_path}!")

if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "worker_1"
    create_child_agent(name)
