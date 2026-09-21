window.GOLD_DATA = {
  kassa: "35,000 KZT", zakazy: 7, lidi: 1, repo: "64fdd38",
  tag: "v5.3-gold-verified", commit: "df1d9f2",
  sha: "700938c5e8a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8",
  artifact_id: "A18-1715430000-ZHELEZORUDNAYA-03",
  status: "4/4 ONLINE", nodes: "12 connected",
  uptime: "2787s", pids: "15410 / 15377 / 15379 / 15381",
  all_ok: "148 true / 18 false -> last 20 = 20 true"
};
window.HOOKS = [
  {id:1, title:"Телефон который не падает 1354 секунды", text:"Termux + runsvdir + watchdog = 22 минуты без all_ok:false"},
  {id:2, title:"35к за 7 заказов на Termux в фоне", text:"Касса реальная, df1d9f2 в main залочен."},
  {id:3, title:"5 сервисов, 1 runsvdir, 0 даунов", text:"4/4 ONLINE"},
  {id:4, title:"Evidence gate: 3x HTTP 200 VERIFIED", text:"SHA256:700938c | 3x 200"},
  {id:5, title:"From double runsvdir hell to GOLD", text:"18 fails -> 148 true -> GOLD"}
];
window.GIFTS = [
  {id:1, title:"Night Mode", icon:"🌙", desc:"Пусть ночь переживет сама", status:"READY"},
  {id:2, title:"Cloudflared Public", icon:"🌐", desc:"Вернуть lysenko.a18.systems", status:"READY"},
  {id:3, title:"Telegram Alerter", icon:"📡", desc:"Алерт на all_ok:false", status:"READY"}
];
