"""Source-exposed finite-rest descriptors, without fitted thermodynamic claims."""
import argparse
import model
import record


def build(pin):
    record.checked(pin);inputs=record.load(record.HERE/'inputs.json')
    return record.pack({'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'acquisition_sha256':record.sha(record.HERE/'acquisition.json'),
        'source_commit':'ec8f3f3bc0898bb440432cb11a434250d6bcbb0c','Git_tree_chain':record.tree_chain(),**model.build(inputs),
        'new_primary_measurements':0,'untouched_holdout':False,'physical_serial_identity_authenticated':False,'actual_SOC_or_stoichiometry_calibrated':False,
        'asymptotic_equilibrium_identified':False,'intrinsic_thermodynamic_hysteresis_identified':False,'regular_solution_material_parameters_fitted':False,
        'pack_energy_or_chemistry_ranking':False,'physical_uncertainty_bounds':False,'operating_authority':'none'})


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['capture','replay']);p.add_argument('--freeze-sha256',required=True);p.add_argument('--study-sha256');a=p.parse_args()
    obj=build(a.freeze_sha256);path=record.HERE/'results/study.json'
    if a.mode=='capture':record.write(path,obj)
    elif record.sha(path)!=a.study_sha256 or path.read_bytes()!=record.encoded(obj):raise ValueError('exact study replay')
    print({'status':'PASS','mode':a.mode,'sha256':record.sha(path),'counts':obj['counts']})
