#!/data/data/com.termux/files/usr/bin/bash
case "$1" in
  enter)
    cd ~/AntiVavilon-sandbox
    echo "[+] Переход в ПЕСОЧНИЦУ (изолированная ветка sandbox)"
    ;;
  sync)
    cd ~/AntiVavilon-sandbox
    git add .
    git commit -m "sandbox: update" 2>/dev/null || true
    cd ~/AntiVavilon
    git merge sandbox
    echo "[✓] Изменения из песочницы успешно влиты в БОЕВОЙ контур!"
    ;;
  clean)
    cd ~/AntiVavilon
    git worktree remove --force ~/AntiVavilon-sandbox 2>/dev/null
    git branch -D sandbox 2>/dev/null
    echo "[✓] Песочница очищена."
    ;;
  *)
    echo "Использование: bash scripts/sandbox.sh {enter|sync|clean}"
    ;;
esac
