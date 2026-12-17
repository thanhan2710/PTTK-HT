"""Render all PlantUML sources in diagrams/puml to PNG in diagrams/images."""
import subprocess, sys, os, glob

ROOT = os.path.dirname(os.path.abspath(__file__))
PUML = os.path.join(ROOT, "puml")
OUT = os.path.join(ROOT, "images")
JAR = os.path.join(os.path.dirname(ROOT), "tools", "plantuml.jar")
DOT = r"C:\Program Files\Graphviz\bin\dot.exe"
os.makedirs(OUT, exist_ok=True)

pattern = sys.argv[1] if len(sys.argv) > 1 else "fig_*.puml"
files = sorted(glob.glob(os.path.join(PUML, pattern)))
ok = True
for f in files:
    cmd = ["java", "-Dfile.encoding=UTF-8", "-DPLANTUML_LIMIT_SIZE=16000", "-jar", JAR, "-charset", "UTF-8",
           "-graphvizdot", DOT, "-tpng", "-o", OUT, f]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", cwd=PUML)
    name = os.path.splitext(os.path.basename(f))[0]
    png = os.path.join(OUT, name + ".png")
    size = os.path.getsize(png) if os.path.exists(png) else 0
    status = "OK " if size > 0 and r.returncode == 0 and "Error" not in (r.stderr + r.stdout) else "ERR"
    if status == "ERR":
        ok = False
    print(status, name, size, (r.stderr + r.stdout).strip()[:300])
sys.exit(0 if ok else 1)
