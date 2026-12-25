"""Build isolated public demo and a separate clean downloadable local app."""
import json
import os
from pathlib import Path
import shutil
import subprocess
from package_local import build_download

ROOT=Path(__file__).resolve().parent

def build():
    npm=shutil.which('npm.cmd' if os.name=='nt' else 'npm')
    if not npm: raise SystemExit('npm is required')
    env=os.environ.copy()
    env.pop('VITE_PUBLIC_DEMO',None)
    subprocess.run([npm,'run','build'],cwd=ROOT/'frontend',env=env,check=True)
    archive=build_download()
    env['VITE_PUBLIC_DEMO']='true'
    subprocess.run([npm,'run','build','--','--outDir','../public-site'],cwd=ROOT/'frontend',env=env,check=True)
    downloads=ROOT/'public-site/downloads'
    downloads.mkdir(exist_ok=True)
    shutil.copyfile(archive,downloads/'sourcewatch-local.zip')
    config={'rewrites':[{'source':'/dashboard','destination':'/index.html'}], 'headers':[{'source':'/downloads/(.*)','headers':[{'key':'Content-Disposition','value':'attachment; filename="SourceWatch-local.zip"'}]},{'source':'/(.*)','headers':[{'key':'X-Content-Type-Options','value':'nosniff'},{'key':'Referrer-Policy','value':'strict-origin-when-cross-origin'}]}]}
    config.update({'framework':None,'installCommand':'echo Static files already built','buildCommand':'echo Static files already built','outputDirectory':'.'})
    (ROOT/'public-site/vercel.json').write_text(json.dumps(config,indent=2),encoding='utf-8')
    print('Public static site ready: public-site (fictional browser-only demo)')

if __name__=='__main__': build()
