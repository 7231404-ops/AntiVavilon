import time, subprocess, requests
CHECKS=[
  ("a18-ai-gateway","http://127.0.0.1:9005/status"),
  ("utopia-1517","http://127.0.0.1:1517/evidence_7bfe469.json"),
  ("llama-brain","http://127.0.0.1:1818/")
]
fails={}
while True:
  for svc,url in CHECKS:
    try:
      r=requests.get(url,timeout=4)
      if r.status_code not in (200,415): raise Exception(r.status_code)
      fails[svc]=0
    except Exception as e:
      fails[svc]=fails.get(svc,0)+1
      print(f"[WATCHDOG v5.5] {svc} DOWN {e} ({fails[svc]})")
      if fails[svc]>=2:
        subprocess.run(["sv","restart",svc])
        fails[svc]=0
  time.sleep(10)
