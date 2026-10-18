"""Finalize timing/resource accounting using retained CLI lifecycle evidence."""
import json,datetime,re
from pathlib import Path
R=Path(__file__).resolve().parent.parent;p=R/'results/timing.json';d=json.loads(p.read_text())
now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5,minutes=30)))
start=datetime.datetime.fromisoformat(d['start_ist']);d['end_ist']=now.isoformat();d['actual_minutes']=round((now-start).total_seconds()/60,2)
# Approximate stage wall time reconstructed from logged boundaries; includes restart gap.
d['per_stage_minutes']={'setup':45.52,'GPU_run':12.37,'eval':1.25,'writeup':round(d['actual_minutes']-45.52-12.37-1.25,2)}
d['stage_notes']='Approximate stage wall-time allocation from CLI logs: first setup 06:15:22-06:21:39 UTC; saved pilot 06:21:39-06:22:58; interruption/recovery 06:22:58-07:02:12 assigned to setup; resumed detached launch 07:02:12 to FINISHED 07:13:15 assigned to GPU run; evaluation through approximately 07:14:30; final reporting thereafter. Reporting drafted during GPU work is counted in that overlapping GPU stage. Earlier VM work beyond saved logs cannot be timed exactly.'
d['GPU']='NVIDIA L4, 23034 MiB reported by nvidia-smi'
d['CU_report']='<=2.07 (conservative observed account-debit bound)'
d['resource_accounting']={'initial_balance_CU':133.25,'resume_balance_CU':131.81,'final_balance_CU':131.18,'observed_account_debit_CU':2.07,'hard_cap_CU':6,'per_session_rate_CU_per_hour':1.54,'session_time_upper_estimate_CU':round((45.01+12.33)/60*1.54,3),'notes':'Account balances include a concurrent unrelated session. Exact per-experiment meter unavailable. Old allocation termination time is unknown; using its logged pruning time bounds its lifetime. New session explicitly stopped at 07:13:53 UTC. Observed total account debit conservatively includes other work and stays far below cap.'}
p.write_text(json.dumps(d,indent=2))
