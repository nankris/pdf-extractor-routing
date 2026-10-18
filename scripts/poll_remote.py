import subprocess,glob,os,json,time
print(subprocess.getoutput('nvidia-smi'))
print(subprocess.getoutput('tail -22 /content/exp131/run.log'))
print('RECORD_COUNTS',len(glob.glob('/content/exp131/results/records/*pilot*')),len(glob.glob('/content/exp131/results/records/*confirm*')))
print(subprocess.getoutput("ps -eo pid,etime,args | grep -E 'launch.sh|scripts/run.py|pip install' | grep -v grep"))
subprocess.run(['tar','-czf','/content/checkpoint131.tar.gz','-C','/content/exp131','results','run.log'])
