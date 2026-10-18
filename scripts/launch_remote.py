import os,subprocess
os.makedirs('/content/exp131',exist_ok=True)
subprocess.run(['tar','-xzf','/content/resume.tar.gz','-C','/content/exp131'],check=True)
script='''#!/bin/bash
set -e
cd /content/exp131
date -u
apt-get update -qq
apt-get install -y -qq tesseract-ocr poppler-utils
pip install -q pymupdf==1.28.2 pymupdf4llm==1.28.2 docling==2.140.0 pdf2image==1.17.0 rapidfuzz==3.14.6 rapidocr==3.10.0 onnxruntime
python scripts/run.py pilot
python scripts/run.py confirm
date -u
'''
open('/content/exp131/launch.sh','w').write(script)
p=subprocess.Popen(['nohup','bash','launch.sh'],cwd='/content/exp131',stdout=open('/content/exp131/run.log','a'),stderr=subprocess.STDOUT,start_new_session=True)
print('DETACHED_PID',p.pid)
