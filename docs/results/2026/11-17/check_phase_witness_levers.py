"""Exact raw split feasibility and species/atom/mass conservation readback."""
from fractions import Fraction as F
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[4];STAGE=OWNER/'successors/phase-witness-v1';sys.path.insert(0,str(STAGE))
import study
def main():
    study.checked('c61399ea235dbefc114d2f4832812c5e7ceb2c50a89e73b35f54cbb1cb21c32d');raw=(STAGE/'results/study.json').read_bytes();d=study.load(raw);source=study.load((OWNER/'successors/gas-thermodynamics-v1/reference.json').read_bytes());mass=[F(source['species'][s]['molar_mass_g_mol']) for s in ('H2_g','O2_g','H2O_g')];checks=0;attempts=0
    for row in d['screens']:
        z=list(map(F,row['case']['composition']));trial=row['trials'][row['minimum_trial_index']];y=list(map(F,d['states'][trial['state_id']]['point']['composition_exact']))
        for attempt in row['finite_attempts']:
            assert 'retained_failure' not in attempt;beta=F(attempt['beta_exact']);r=list(map(F,d['states'][attempt['remainder_state_id']]['point']['composition_exact']));reconstructed=[beta*a+(1-beta)*b for a,b in zip(y,r)]
            predicates=[0<beta<1,all(a>=0 for a in z+y+r) and sum(z)==sum(y)==sum(r)==1,*[a==b for a,b in zip(z,reconstructed)],sum((a*m for a,m in zip(z,mass)),F(0))==sum((a*m for a,m in zip(reconstructed,mass)),F(0)),2*z[0]+2*z[2]==2*reconstructed[0]+2*reconstructed[2],2*z[1]+z[2]==2*reconstructed[1]+reconstructed[2]]
            assert len(predicates)==8 and all(predicates);checks+=8;attempts+=1
    out={'status':'PASS','finite_attempts':attempts,'exact_rational_predicates':checks,'primary_sha256':study.sha(raw),'scope':'Every recorded finite attempt has exact feasible molar phase weights,normalized nonnegative compositions,all3 species,H/O atoms and source molar mass conservation.No global minimum or empirical assertion.','global_stability_certified':False,'empirical_validation':False,'control_authority':'none'}
    study.exclusive(Path(__file__).parent/'phase-witness-exact-levers.json',out);print('PASS',attempts,'finite splits',checks,'exact rational predicates')
if __name__=='__main__':main()
