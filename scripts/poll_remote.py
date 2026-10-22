import subprocess,glob,os,json,time
print(subprocess.getoutput('nvidia-smi'))
print(subprocess.getoutput('tail -22 /content/pdf-routing/run.log'))
print('RECORD_COUNTS',len(glob.glob('/content/pdf-routing/results/records/*pilot*')),len(glob.glob('/content/pdf-routing/results/records/*confirm*')))
print(subprocess.getoutput("ps -eo pid,etime,args | grep -E 'launch.sh|scripts/run.py|pip install' | grep -v grep"))
subprocess.run(['tar','-czf','/content/checkpoint.tar.gz','-C','/content/pdf-routing','results','run.log'])
