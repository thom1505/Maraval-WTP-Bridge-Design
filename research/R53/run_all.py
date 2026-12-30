"""Regenerate in a separate folder with the installed dependencies. No network access required."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys,shutil,os,tempfile,subprocess,argparse
import pandas as pd
HERE=Path(__file__).resolve().parent
def main():
    if not __debug__ or os.environ.get('PYTHONOPTIMIZE'):
        raise RuntimeError('Run without Python optimisation so validation assertions stay active')
    ap=argparse.ArgumentParser()
    ap.add_argument('--workers',type=int,choices=[1,2,3,4],default=2)
    args=ap.parse_args()
    root=Path(tempfile.mkdtemp(prefix='replication-',dir=HERE))
    print('New run in',root,flush=True)
    for f in [*HERE.glob('*.py'),HERE/'flows.csv']:
        shutil.copy2(f,root/f.name)
    shutil.copytree(HERE/'reference_r52',root/'reference_r52')
    def launch(name,*args,location=None):
        cwd=root/(location or 'logs')
        cwd.mkdir(exist_ok=True)
        l=cwd/(Path(name).stem+'.log')
        print('Running',name,*args,'in',cwd.name,flush=True)
        with l.open('w',encoding='utf8') as stream:
            attempt=subprocess.run([sys.executable,'-u',str(root/name),*args],cwd=cwd,
                          stdout=stream,stderr=subprocess.STDOUT)
        if attempt.returncode:
            print(l.read_text(errors='replace')[-2500:])
            raise RuntimeError(f'See {l} for details')
    def grid(g):
        launch('study.py','--grid',g,location=g)
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(grid,['U5','U2p5','U1','F7']))
    launch('maraval_r52.py','--out',str(root/'results'/'R52'))
    launch('check_results.py',str(root/'results'/'R52'))
    for f in ['hydraulic.py','bracket.py','check_dense.py','verify.py','figures.py','original_figure.py','audit.py']:
        launch(f)
    for f in sorted((HERE/'results').rglob('*.csv')):
        copy=root/f.relative_to(HERE)
        pd.testing.assert_frame_equal(pd.read_csv(f),pd.read_csv(copy),atol=1.e-8,rtol=1.e-7,check_dtype=False)
    print('PASS. All reference CSVs agree within tolerance. Results are in',root/'results')
if __name__=='__main__':main()
