"""Read full serialized amounts as exact rationals,including ideal controls."""
from fractions import Fraction as F
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[4];STAGE=OWNER/'successors/reactive-mixture-v1';sys.path.insert(0,str(STAGE))
import study
def main():
    _,reference,_=study.checked('40bc7332ab88a8a8b072f1036a8d32f3853559bd6c05faed82c9d89452e7516e');raw=(STAGE/'results/study.json').read_bytes();report=study.load(raw)
    points=[v['point'] for v in report['fixed_states']]+[v['result']['point'] for v in report['equilibria']+report['ideal_equilibria']]
    masses=[F(reference['species'][name]['molar_mass_g_mol']) for name in ('H2_g','O2_g','H2O_g')];checks=0
    for point in points:
        n=list(map(F,point['n_mol']))
        for condition in (2*n[0]+2*n[2]==4,2*n[1]+n[2]==2,sum(n)==F(point['N_mol']),sum((x*y for x,y in zip(n,masses)),F(0))==2*masses[0]+masses[1]):
            assert condition;checks+=1
    assert len(points)==171 and checks==684
    result={'status':'PASS','raw_parcels':len(points),'exact_rational_atom_amount_mass_identities':checks,'primary_sha256':study.sha(raw),'scope':'Full finite-decimal species amounts,including all9 ideal controls,retain exact H/O atoms,total amount and source molar mass. Thermodynamic output rounding is separate;no empirical accuracy or global-phase assertion.','empirical_validation':False,'control_authority':'none'}
    study.exclusive(Path(__file__).parent/'reactive-mixture-exact-atoms.json',result);print('PASS',len(points),'parcels',checks,'exact rational identities')
if __name__=='__main__':main()
