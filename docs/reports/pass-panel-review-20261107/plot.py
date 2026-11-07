"""Static figures from saved analysis; no structure inference or reward changes."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
data = json.loads((ROOT/'runs/20261107-research-guide-feedback-2h-001/pass-panel-analysis.json').read_text())
amino = list('ACDEFGHIKLMNPQRSTVWY')
counts = data['sequence']['cdr3_position_counts']
values = np.asarray([[c.get(a,0)/182 for c in counts] for a in amino])
fig, axes = plt.subplots(1,2,figsize=(12,5.2),layout='constrained',gridspec_kw={'width_ratios':[1.1,1]})
ax = axes[0]
im = ax.imshow(values,aspect='auto',vmin=0,vmax=1,cmap='Blues')
ax.set_xticks(range(12), range(1,13));ax.set_yticks(range(20), amino)
ax.set_xlabel('Position within numbered CDR3');ax.set_ylabel('Amino acid')
ax.set_title('182 distinct sequences: conserved CDR3 core')
for i in range(12):
    top = int(np.argmax(values[:,i]));value=values[top,i]
    ax.text(i,top,f'{value:.0%}',ha='center',va='center',fontsize=8,color='white' if value>.55 else 'black')
fig.colorbar(im,ax=ax,shrink=.7,label='Fraction of unique sequences')
ax = axes[1]
for arm, color, label in [('standard','#d57a26','Original (71)'),('discovery','#247ba0','Feedback (123)')]:
    rows = [r for r in data['occurrences'] if r['arm']==arm]
    ax.scatter([r['nearest_initial_pass']['total_cdr_edits'] for r in rows],
               [r['prediction_vs_seed']['epitope_jaccard_5A'] for r in rows],
               s=30,color=color,label=label,alpha=.65,edgecolors='none')
outlier=next(r for r in data['occurrences'] if r['candidate_id']=='cand-0e7ad7e38b3e1f7f9712de41')
ax.annotate('RFVLTPGRARTV\n(no GRAF / terminal Y)',
            (outlier['nearest_initial_pass']['total_cdr_edits'],outlier['prediction_vs_seed']['epitope_jaccard_5A']),
            xytext=(8,.50),fontsize=9,arrowprops={'arrowstyle':'->','color':'#444'})
ax.set(xlabel='Total CDR edits to nearest historical pass',ylabel='Target contact overlap with seed (Jaccard)',
       title='Sequence variation retains a similar epitope',ylim=(.46,1),xlim=(0,19))
ax.legend(loc='lower left',frameon=False);ax.grid(alpha=.18)
fig.suptitle('CEP164-NTD passing candidates: sequence and predicted-interface review',fontsize=13)
fig.savefig(OUT/'sequence-and-interface.png',dpi=180)
plt.close(fig)
