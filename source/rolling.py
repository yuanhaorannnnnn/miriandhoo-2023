"""Rigid initial roll for the tray-facing stick. The slope refinement alone
is poorly conditioned when a handle is wedged against pickles or another
handle. Do not accept poses which visibly stretch a stick or the meat.
"""
from pathlib import Path
import numpy as np
import sys,json
from satay_cut import Plate,Rx,settle,tests,sha
class Arranged(Plate):
    def initial(self,params):
        starts=super().initial(params)
        for j,r in enumerate(self.turns,1):
            mat=starts[j]
            old=mat[:3,:3].copy()
            mat[:3,:3]=old@Rx(r)
            mat[:3,3]+=(old-mat[:3,:3])@self.centres[j]
        return starts
def run(lib,folder,indices):
    dish=Arranged(lib,folder/'stage.npz')
    defaults=list(tests())
    examples=[
      (10,[.135,-.04,-.576,.105],.664),
      (13,[.135,-.05,-.597,-.422],.592),
      (14,[.135,-.04,-.576,.081],.574),
      (11,[.135,-.06,-.585,.171],.71),
      (10,[.135,-.03,-.588,.115],.427),
      (3,[.154,-.083,-.838,.158],.52),
      (1,[.154,-.033,-.845,.192],.433),
      (2,[.16,-.049,-1.11,.16],.58),
      (16,[.14,-.115,-1.23,.72],.46)]
    for j in indices:
        index,roll,rate=examples[j-100]
        dish.turns=roll
        trial=settle(dish,defaults[index],18,rate)
        trial.update(sequence=j,roll=roll,variant=index,rate=rate)
        trial['scripts']={k:sha(Path(__file__).with_name(k))for k in ['balance.py','settling.py','overhang.cpp','on_plate.py','satay_cut.py','rolling.py']}
        dest=folder/f'pose-{j}.json'
        assert not dest.exists()
        dest.write_text(json.dumps(trial,indent=1)+'\n')
        print(j,trial['iteration'],trial['fit']['active'],np.round(trial['stretch'],5),round(trial['top_span_mm'],2),
              trial['lower_parents'],np.round(trial['fit']['z_mm'],2),flush=True)
    dish.lib.clear()
if __name__=='__main__':run(*map(lambda s:Path(s).resolve(),sys.argv[1:3]),list(map(int,sys.argv[3:])))
