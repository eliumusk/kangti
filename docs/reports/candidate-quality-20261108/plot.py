"""Static structural views and raw metrics for reviewed representatives."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from Bio.PDB import PDBParser, Superimposer

ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent
rows=json.loads((OUT/'representatives.json').read_text())['representatives']
parser=PDBParser(QUIET=True)
fig=plt.figure(figsize=(11,9),layout='constrained')
for index,label in enumerate(['GSN-A','ARC-A','BCMA-A','CXCL13-A']):
    row=next(r for r in rows if r['label']==label)
    # Reference files are canonical frozen inputs; predictions come from first pass.
    reference=parser.get_structure('seed',str(ROOT/'targets'/row['target']/'seed-complex.pdb'))[0]
    predicted=parser.get_structure('prediction',row['prediction_path'])[0]
    align=Superimposer();align.set_atoms([r['CA'] for r in reference['A']],[r['CA'] for r in predicted['A']])
    rot,trans=align.rotran
    target=np.array([r['CA'].coord for r in reference['A']])
    seed=np.array([r['CA'].coord for r in reference['B']])
    binder=np.array([r['CA'].coord for r in predicted['B']])@rot+trans
    ax=fig.add_subplot(2,2,index+1,projection='3d')
    for points,color,name in [(target,'#666666','Target reference'),(seed,'#db8b25','Seed binder'),(binder,'#247ba0','Candidate AF3')]:
        ax.plot(*points.T,color=color,linewidth=1.3,label=name)
    allpoints=np.vstack([target,seed,binder]);center=(allpoints.max(0)+allpoints.min(0))/2
    width=(allpoints.max(0)-allpoints.min(0)).max()/2+3
    ax.set(xlim=(center[0]-width,center[0]+width),ylim=(center[1]-width,center[1]+width),zlim=(center[2]-width,center[2]+width))
    ax.set_box_aspect((1,1,1));ax.set_axis_off();ax.view_init(elev=22,azim=-55)
    overlap=row['relative_to_seed']['epitope_jaccard_5A']
    note='\nReference is not an independent new-binding validation' if label=='CXCL13-A' else ''
    ax.set_title(f'{label}: target-contact overlap {overlap:.2f}{note}',fontsize=10)
    if index==0:ax.legend(loc='upper left',fontsize=8)
fig.suptitle('Predicted candidate placement after target alignment\nC-alpha traces; no independent binder fitting',fontsize=13)
fig.savefig(OUT/'representative-poses.png',dpi=180)
plt.close(fig)
