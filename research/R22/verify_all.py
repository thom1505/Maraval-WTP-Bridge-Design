import os,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parent
env=dict(os.environ,OPENBLAS_NUM_THREADS="1")
def run(*args):
    subprocess.run([sys.executable,"-B",*args],cwd=root,env=env,check=True)
for script in ("revisions/R21/resistance_screen.py","revisions/R22/compatibility.py","build_preview.py"):
    run(script)
for rev in ("R16","R19","R20","R21","R22"):
    run("-m","unittest","discover","-s",f"revisions/{rev}","-v")
print("R22 calculations and available unit tests completed.")
