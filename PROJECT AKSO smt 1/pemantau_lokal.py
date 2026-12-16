
import json, os, sys, threading, time
import psutil

target = psutil.Process(int(sys.argv[1]))
diri = os.getpid()

def sampel(st):
    t = time.perf_counter() - st["t0"]
    st["cpu"].append([t, psutil.cpu_percent(percpu=True)])
    rss = 0
    try:
        procs = [target] + target.children(recursive=True)
    except psutil.Error:
        procs = [target]
    for p in procs:
        if p.pid in st["kecuali"]:
            continue
        try:
            rss += p.memory_info().rss
        except psutil.Error:
            pass
    st["rss"] = max(st["rss"], rss)

st = None
for baris in sys.stdin:
    perintah = baris.split()
    if perintah[0] == "mulai":
        interval = float(perintah[1])
        st = {"cpu": [], "rss": 0, "kecuali": {diri, int(perintah[2])}, "henti": threading.Event()}
        psutil.cpu_percent(percpu=True)
        st["t0"] = time.perf_counter()
        def loop(st=st, interval=interval):
            while not st["henti"].wait(interval):
                sampel(st)
        st["th"] = threading.Thread(target=loop, daemon=True)
        st["th"].start()
        print("ok", flush=True)
    elif perintah[0] == "henti":
        st["henti"].set()
        st["th"].join()
        sampel(st)
        print(json.dumps({"cpu": st["cpu"], "rss": st["rss"]}), flush=True)
