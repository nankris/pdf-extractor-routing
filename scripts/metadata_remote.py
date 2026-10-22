import subprocess,json,platform,datetime,pathlib
p=pathlib.Path('/content/pdf-routing/results')
(p/'environment.txt').write_text(subprocess.getoutput('pip freeze')+'\n\n'+subprocess.getoutput('tesseract --version')+'\n\n'+subprocess.getoutput('pdftoppm -v'))
(p/'hardware.txt').write_text(subprocess.getoutput('nvidia-smi')+'\n\n'+subprocess.getoutput('lscpu')+'\n\n'+platform.platform())
print('metadata saved',datetime.datetime.now().isoformat())
