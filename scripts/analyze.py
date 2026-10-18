import json,sys
from pathlib import Path
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent.parent;O=ROOT/'results';F=ROOT/'figures';F.mkdir(exist_ok=True)
df=pd.DataFrame([json.loads(x.read_text()) for x in sorted((O/'records').glob('*.json'))]);df['rss_sample_missing']=df.peak_rss_mb.eq(0);df.to_csv(O/'raw_metrics.csv',index=False);d=df[df.split=='confirm'].copy();d.loc[d.peak_rss_mb.eq(0),'peak_rss_mb']=np.nan
index=df[['id','split','type','engine']].copy()
index['text_path']=['results/parsed/'+e+'_'+i+'.txt' for e,i in zip(index.engine,index.id)]
index['cells_path']=['results/parsed/'+e+'_'+i+'.cells.json' for e,i in zip(index.engine,index.id)]
index['preregistered_router_choice']=[e=={'digital':'pymupdf','table':'docling','scan':'tesseract'}[t] for e,t in zip(index.engine,index.type)]
index.to_csv(O/'parsed_index.csv',index=False)
engines=['pymupdf','pymupdf4llm','docling','tesseract'];types=['digital','table','scan'];labels=['PyMuPDF','PyMuPDF4LLM','Docling','Tesseract'];route=[0,2,3];rng=np.random.default_rng(131);B=10000
assert len(d)==360,len(d)
arr={m:np.array([d[d.type==t].pivot(index='id',columns='engine',values=m)[engines].values for t in types]) for m in ['accuracy','latency_s','peak_rss_mb','nes']}
idx=rng.integers(0,30,(3,B,30));boot={m:np.stack([x[t][idx[t]].mean(1) for t in range(3)]) for m,x in arr.items()}
ci=lambda a,q=(.025,.975):np.quantile(a,q,axis=0).tolist()
a=arr['accuracy'].mean(1);acc=a.mean(0);lat=arr['latency_s'].mean((0,1));best=int(acc.argmax());ba=boot['accuracy'].mean(0);bl=boot['latency_s'].mean(0);bb=ba.argmax(1)
racc=np.mean([a[t,route[t]] for t in range(3)]);rlat=np.mean([arr['latency_s'][t,:,route[t]].mean() for t in range(3)])
bracc=np.mean(np.stack([boot['accuracy'][t,:,route[t]] for t in range(3)]),0);brlat=np.mean(np.stack([boot['latency_s'][t,:,route[t]] for t in range(3)]),0)
delta=bracc-ba[np.arange(B),bb];speed=1-brlat/bl[np.arange(B),bb]
deficits=(a.max(1)[:,None]-a).max(0);bdef=(boot['accuracy'].max(2)[:,:,None]-boot['accuracy']).max(0);h1ci=ci(bdef,(.00625,.99375));h1='PROVEN' if min(h1ci[0])>.02 else 'DISPROVEN' if min(h1ci[1])<=.02 else 'INCONCLUSIVE'
dci=ci(delta);sci=ci(speed);h2='PROVEN' if dci[0]>.02 and sci[0]>.1 else 'DISPROVEN' if dci[1]<.02 or sci[1]<.1 else 'INCONCLUSIVE'
summary=dict(n_per_type=30,pilot_pages=15,bootstrap_resamples=B,best_single=engines[best],H1=h1,H2=h2,H1_deficits=deficits.tolist(),H1_adjusted_ci=h1ci,router_accuracy=float(racc),router_accuracy_ci=ci(bracc),best_single_accuracy=float(acc[best]),accuracy_gain=float(racc-acc[best]),accuracy_gain_ci=dci,router_latency_s=float(rlat),router_latency_ci=ci(brlat),best_single_latency_s=float(lat[best]),latency_reduction=float(1-rlat/lat[best]),latency_reduction_ci=sci,errors=df[df.error.notna()][['id','engine','error']].to_dict('records'))
rows=[]
for e,name in enumerate(engines):
 row=dict(engine=name,accuracy=float(acc[e]),accuracy_ci=ci(ba[:,e]),latency_s=float(lat[e]),latency_ci=ci(bl[:,e]),peak_rss_mb=float(d[d.engine==name].peak_rss_mb.max()))
 for t,typ in enumerate(types):row[typ]=float(a[t,e]);row[typ+'_ci']=ci(boot['accuracy'][t,:,e])
 rows.append(row)
summary['engines']=rows
summary['routing_policy']=[dict(type=t,engine=engines[route[i]],accuracy=float(a[i,route[i]]),accuracy_ci=ci(boot['accuracy'][i,:,route[i]]),latency_s=float(arr['latency_s'][i,:,route[i]].mean()),latency_ci=ci(boot['latency_s'][i,:,route[i]])) for i,t in enumerate(types)]
d.groupby(['type','engine'])[['accuracy','nes','cell_f1','latency_s','peak_rss_mb','lost_fields','total_fields']].mean().to_csv(O/'per_type_metrics.csv')
d.groupby(['type','engine'])[['lost_fields','total_fields']].sum().to_csv(O/'lost_fields.csv')
# Exploratory policy selected on confirmation: highest mean accuracy, fastest exact tie.
provisional=[min(np.flatnonzero(np.isclose(a[t],a[t].max(),rtol=0,atol=1e-12)),key=lambda e:arr['latency_s'][t,:,e].mean()) for t in range(3)]
summary['provisional_policy']=[dict(type=t,engine=engines[provisional[i]],accuracy=float(a[i,provisional[i]]),latency_s=float(arr['latency_s'][i,:,provisional[i]].mean()),status='EXPLORATORY: selected on confirmation; requires fresh validation') for i,t in enumerate(types)]
summary['provisional_accuracy']=float(np.mean([a[t,provisional[t]] for t in range(3)]))
summary['provisional_latency_s']=float(np.mean([arr['latency_s'][t,:,provisional[t]].mean() for t in range(3)]))
(O/'provisional_policy.json').write_text(json.dumps(summary['provisional_policy'],indent=2))
(O/'summary.json').write_text(json.dumps(summary,indent=2));pd.DataFrame(rows).to_csv(O/'summary.csv',index=False)
plt.rcParams.update({'font.size':12,'axes.titlesize':16,'axes.labelsize':13,'figure.dpi':150,'savefig.dpi':150})
colors=['#0072B2','#E69F00','#009E73','#CC79A7']
fig,axs=plt.subplots(1,3,figsize=(13,4.5),sharey=True)
for t,ax in enumerate(axs):
 low,high=np.array(ci(boot['accuracy'][t]));ax.bar(np.arange(4),a[t]*100,color=colors,yerr=np.maximum(0,np.array([a[t]-low,high-a[t]])*100),capsize=4)
 ax.set_xticks(range(4),labels,rotation=35,ha='right');ax.set_title(['Digital text (NES)','Tables (cell F1)','Real scans (NES)'][t]);ax.set_ylim(0,108);ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
axs[0].set_ylabel('Accuracy (%)');fig.suptitle('Accuracy across controlled PDFs and real scans',y=1.02);fig.tight_layout();fig.savefig(F/'accuracy_by_type.png',bbox_inches='tight');plt.close(fig)
fig,ax=plt.subplots(figsize=(8,5))
for e in range(4):ax.scatter(lat[e],100*acc[e],s=110,color=colors[e]);ax.annotate(labels[e],(lat[e],100*acc[e]),xytext=(8,-4),textcoords='offset points')
ax.scatter(rlat,100*racc,s=160,marker='*',color='#333333');ax.annotate('Fixed router',(rlat,100*racc),xytext=(8,8),textcoords='offset points');ax.set_xlim(0,max(float(lat.max()),float(rlat))*1.35);ax.set_xlabel('Mean warm extraction latency (seconds/page)');ax.set_ylabel('Equal-type composite accuracy (%)');ax.set_title('Accuracy and latency on 90 fresh pages');ax.grid(alpha=.2);fig.tight_layout();fig.savefig(F/'accuracy_latency.png');plt.close(fig)
fig,ax=plt.subplots(figsize=(9,4.5));means=d.groupby('engine').peak_rss_mb.max().reindex(engines).values;ax.bar(labels,means/1024,color=colors);ax.set_ylabel('Maximum sampled process-tree RSS (GiB)');ax.set_title('Host-memory footprint during confirmation');ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True);fig.tight_layout();fig.savefig(F/'memory.png');plt.close(fig)
fig,ax=plt.subplots(figsize=(13,3.8));ax.axis('off');cells=[]
for e,row in enumerate(rows):cells.append([labels[e]]+[f'{100*a[t,e]:.1f}%' for t in range(3)]+[f"{100*row['accuracy']:.1f}% [{100*row['accuracy_ci'][0]:.1f}, {100*row['accuracy_ci'][1]:.1f}]",f"{row['latency_s']:.3f}"])
cells.append(['Fixed router']+[f'{100*a[t,route[t]]:.1f}%' for t in range(3)]+[f'{100*racc:.1f}% [{100*ci(bracc)[0]:.1f}, {100*ci(bracc)[1]:.1f}]',f'{rlat:.3f}'])
tab=ax.table(cellText=cells,colLabels=['Engine','Digital NES','Table cell F1','Scan NES','Composite [95% CI]','Seconds/page'],loc='center',cellLoc='center',colWidths=[.16,.12,.13,.12,.29,.15]);tab.auto_set_font_size(False);tab.set_fontsize(11);tab.scale(1,1.9)
for (r,c),cell in tab.get_celld().items():
 if r==0:cell.set_facecolor('#17435e');cell.set_text_props(color='white',weight='bold')
 elif r%2:cell.set_facecolor('#eaf1f5')
ax.set_title('Main results: 30 fresh pages per type',pad=20);fig.text(.5,.03,'Composite: equal weight to three different metrics. Router assumes known types; warm latency excludes startup.',ha='center',fontsize=10);fig.savefig(F/'table.png',bbox_inches='tight');plt.close(fig)
print(json.dumps(summary,indent=2))
