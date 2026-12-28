"""Exclusive source sealing, eighteen-output capture and exact offline replay."""
import argparse
from datetime import datetime, timezone
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parents[1]
OWNER = HERE.parents[1]
sys.path.insert(0,str(HERE/"src"))
import gas_thermodynamics_v1 as model

OLD_FREEZE_SHA = "190e2f225e66fa284ae0cf6a1b13ae70f790048ef5774558a989e70f481c3f25"
OLD_RECEIPT_SHA = "afbeb7da3488e1107835492d8cc3ea4e8d256920978380442ab360672167a564"


def write_new(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:stream.write(model.canonical(value)+b"\n")


def inventory():
    paths = ["README.md","protocol.json","schema.json","reference.json","source-audit.json",
             "src/gas_thermodynamics_v1.py","scripts/study.py","tests/test_gas_thermodynamics_v1.py",
             "development-checks.json","development-checks-v1.0.1.json","examples/T500-reference.unit.json","examples/T700-all_high.unit.json","examples/unit-fixtures.json"]
    return {name:model.sha((HERE/name).read_bytes()) for name in paths}


def prior_bindings():
    path = OWNER/"successors/standard-thermodynamics-v1/freeze.json"
    if model.sha(path.read_bytes()) != OLD_FREEZE_SHA:raise ValueError("prior thermodynamics freeze changed")
    old = model.strict_json(path.read_bytes())
    bindings = {**old["source"],**old["prior_work"],str(path.relative_to(OWNER)):OLD_FREEZE_SHA}
    receipt_path=path.parent/"receipt.json"
    if model.sha(receipt_path.read_bytes()) != OLD_RECEIPT_SHA:raise ValueError("prior first-output receipt changed")
    receipt=model.strict_json(receipt_path.read_bytes())
    for entry in receipt["payloads"].values():
        bindings[str((path.parent/entry["path"]).relative_to(OWNER))]=entry["sha256"]
    bindings[str((path.parent/"results/diagnostics.json").relative_to(OWNER))]=receipt["diagnostics_sha256"]
    for name in ("receipt.json","verification.json","results/diagnostics.json",
                 "results/ideal_gas-oxygen-onboard.json","results/ideal_gas-oxygen-external.json",
                 "results/liquid-oxygen-onboard.json","results/liquid-oxygen-external.json"):
        rel = "successors/standard-thermodynamics-v1/"+name
        if rel not in bindings:bindings[rel] = model.sha((OWNER/rel).read_bytes())
    for name,expected in bindings.items():
        if model.sha((OWNER/name).read_bytes()) != expected:raise ValueError("prior scientific source/evidence changed: "+name)
    return bindings


def cases():
    protocol = model.strict_json((HERE/"protocol.json").read_bytes())
    profiles = list(model.PRESSURE_PROFILES)
    if (protocol["schema_version"] != model.VERSION or protocol["reference_card_sha256"] != model.REFERENCE_SHA256 or
        protocol["temperatures_K"] != ["500","700","1000"] or protocol["profile_order"] != profiles or
        protocol["scheduled_outputs"] != 18 or protocol["species_order"] != list(model.SPECIES)):
        raise ValueError("registered18-case protocol changed")
    requests = [model.request(t,p) for t in protocol["temperatures_K"] for p in profiles]
    if [r["case_id"] for r in requests] != protocol["case_ids"] or any(
        protocol["pressure_profiles_Pa"][p] != dict(zip(model.SPECIES,model.PRESSURE_PROFILES[p])) for p in profiles):
        raise ValueError("case identity, order or pressures changed")
    return requests


def freeze_check():
    frozen = model.strict_json((HERE/"freeze.json").read_bytes())
    if frozen["files"] != inventory():raise ValueError("frozen gas producer source/data changed")
    for name,expected in frozen["prior_work"].items():
        if model.sha((OWNER/name).read_bytes()) != expected:raise ValueError("retained prior evidence changed: "+name)
    model.reference();cases()
    return frozen


def seal_source():
    if (HERE/"results/receipt.json").exists():raise ValueError("first18-output receipt already exists")
    for request in cases():
        if (HERE/"results"/(request["case_id"]+".json")).exists():raise ValueError("first scientific output already exists")
    model.reference()
    value = {"schema_version":model.VERSION,"files":inventory(),"prior_work":prior_bindings(),
             "frozen_at_utc":datetime.now(timezone.utc).isoformat().replace("+00:00","Z"),
             "registration":"Local source/protocol/data/interface seal after exposed unit fixtures and same-team scientific review, before first registered18-output capture; coordinate AE03 consumer source seal before producer capture. Not an external preregistration or independent observation.",
             "scope":"Only new-stage scientific files and explicit prior freezes/evidence; no living owner/root README or registry navigation.",
             "source_exports_or_copies":0}
    write_new(HERE/"freeze.json",value)
    return {"frozen_files":len(value["files"]),"prior_scientific_files":len(value["prior_work"]),"freeze_raw_sha256":model.sha((HERE/"freeze.json").read_bytes())}


def envelope(path,value):
    return {"schema_version":"0.1.0","artifact_id":"EN-02:"+value["payload_id"],"project_id":"EN-02",
            "artifact_type":"PureIdealGasReactionThermodynamics","producer_version":model.VERSION,
            "payload_path":path.name,"payload_sha256":model.sha(path.read_bytes()),"payload_schema":model.VERSION,
            "evidence_class":"derived","units":dict(model.UNITS),
            "provenance":{"source_refs":["NIST-WebBook-SRD69-Shomate","NIST-CODATA-SI-constants"],
                "created_at":datetime.now(timezone.utc).isoformat().replace("+00:00","Z"),
                "producer_revision":value["source"]["implementation_sha256"],"parent_artifact_ids":[]},
            "limitations":value["limits"]}


def validate_envelope(path,value):
    sidecar = path.with_name(path.name+".artifact.json")
    actual = model.strict_json(sidecar.read_bytes());expected = envelope(path,value)
    expected["provenance"]["created_at"] = actual.get("provenance",{}).get("created_at")
    if actual != expected or type(expected["provenance"]["created_at"]) is not str:
        raise ValueError("payload sidecar identity, source, units or integrity differs")


def run(output):
    freeze_check();requests = cases()
    reserved = [output/"receipt.json",output/"fit-boundary.json"]
    for r in requests:
        path=output/(r["case_id"]+".json");reserved.extend((path,path.with_name(path.name+".artifact.json")))
    if any(p.exists() for p in reserved):raise ValueError("refusing first registered evidence overwrite")
    outcomes=[]
    for request in requests:
        path = output/(request["case_id"]+".json")
        try:
            value = model.calculate(request)
            write_new(path,value)
            sidecar=path.with_name(path.name+".artifact.json");write_new(sidecar,envelope(path,value))
            outcomes.append({"case_id":request["case_id"],"status":"complete","payload_id":value["payload_id"],
                "payload_path":path.name,"payload_raw_sha256":model.sha(path.read_bytes()),
                "payload_bytes":path.stat().st_size,
                "payload_canonical_sha256":model.digest(value),"artifact_path":sidecar.name,
                "artifact_raw_sha256":model.sha(sidecar.read_bytes())})
        except Exception as exc:
            outcomes.append({"case_id":request["case_id"],"status":"failed","failure":{"type":type(exc).__name__,"reason":str(exc)},
                             "payload_written":path.exists(),"payload_raw_sha256":model.sha(path.read_bytes()) if path.exists() else None})
    try:
        diagnostic=model.boundary_diagnostic();write_new(output/"fit-boundary.json",diagnostic)
        boundary={"status":"complete","path":"fit-boundary.json","raw_sha256":model.sha((output/"fit-boundary.json").read_bytes())}
    except Exception as exc:
        boundary={"status":"failed","failure":{"type":type(exc).__name__,"reason":str(exc)}}
    receipt={"schema_version":model.VERSION,"recorded_at_utc":datetime.now(timezone.utc).isoformat().replace("+00:00","Z"),
             "scheduled":18,"attempted":len(outcomes),"succeeded":sum(x["status"]=="complete" for x in outcomes),
             "failed":sum(x["status"]=="failed" for x in outcomes),"outputs":outcomes,"fit_boundary":boundary,
             "case_order":[r["case_id"] for r in requests],
             "protocol_raw_sha256":model.sha((HERE/"protocol.json").read_bytes()),
             "protocol_canonical_sha256":model.digest(model.strict_json((HERE/"protocol.json").read_bytes())),
             "schema_raw_sha256":model.sha((HERE/"schema.json").read_bytes()),
             "freeze_raw_sha256":model.sha((HERE/"freeze.json").read_bytes()),"reference_card_sha256":model.REFERENCE_SHA256,
             "producer_implementation_sha256":model.IMPLEMENTATION_SHA256,"new_measurements":0,"new_independent_confirmatory_units":0,
             "claim_limit":"Pure ideal-gas reference and complete consumed-mass arithmetic only; no device/installed/mission performance or empirical uncertainty."}
    write_new(output/"receipt.json",receipt)
    summary={k:receipt[k] for k in ("scheduled","attempted","succeeded","failed")}
    summary.update(fit_boundary_status=boundary["status"],fit_boundary_failed=boundary["status"]!="complete")
    return summary


def replay(output):
    freeze_check();receipt=model.strict_json((output/"receipt.json").read_bytes());requests=cases()
    if (receipt["scheduled"] != 18 or receipt["attempted"] != 18 or receipt["succeeded"] != 18 or receipt["failed"] != 0 or
        receipt["case_order"] != [r["case_id"] for r in requests] or [x["case_id"] for x in receipt["outputs"]] != receipt["case_order"]):
        raise ValueError("retained matrix denominator/identity differs")
    if (receipt["schema_version"] != model.VERSION or receipt["reference_card_sha256"] != model.REFERENCE_SHA256 or
        receipt["producer_implementation_sha256"] != model.IMPLEMENTATION_SHA256 or
        receipt["protocol_raw_sha256"] != model.sha((HERE/"protocol.json").read_bytes()) or
        receipt["protocol_canonical_sha256"] != model.digest(model.strict_json((HERE/"protocol.json").read_bytes())) or
        receipt["schema_raw_sha256"] != model.sha((HERE/"schema.json").read_bytes())):
        raise ValueError("retained source/protocol/schema differs")
    if receipt["freeze_raw_sha256"] != model.sha((HERE/"freeze.json").read_bytes()):raise ValueError("retained freeze differs")
    for request,entry in zip(requests,receipt["outputs"]):
        if entry["status"] != "complete":raise ValueError("failed first output retained; no successful full replay claim")
        path=output/entry["payload_path"];value=model.calculate(request)
        if (path.read_bytes() != model.canonical(value)+b"\n" or path.stat().st_size != entry["payload_bytes"] or model.sha(path.read_bytes()) != entry["payload_raw_sha256"] or
            model.digest(value) != entry["payload_canonical_sha256"] or value["payload_id"] != entry["payload_id"]):
            raise ValueError("first scientific payload replay differs: "+request["case_id"])
        validate_envelope(path,value)
        if model.sha((output/entry["artifact_path"]).read_bytes()) != entry["artifact_raw_sha256"]:raise ValueError("first sidecar changed")
    if (receipt["fit_boundary"]["status"] != "complete" or
        model.sha((output/"fit-boundary.json").read_bytes()) != receipt["fit_boundary"]["raw_sha256"] or
        (output/"fit-boundary.json").read_bytes() != model.canonical(model.boundary_diagnostic())+b"\n"):
        raise ValueError("first fit-boundary diagnostic replay differs")
    return {"status":"PASS_EXACT18PAYLOAD_REPLAY","outputs":18,"source_files_unchanged":True}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation",choices=("freeze","check-bindings","run","replay"))
    parser.add_argument("--out",type=Path,default=HERE/"results")
    args=parser.parse_args()
    if args.operation=="freeze":result=seal_source()
    elif args.operation=="check-bindings":result={"status":"PASS_BINDINGS","source_files":len(freeze_check()["files"])}
    elif args.operation=="run":result=run(args.out)
    else:result=replay(args.out)
    print(model.canonical(result).decode())
    if result.get("failed",0) or result.get("fit_boundary_failed",False):raise SystemExit(1)


if __name__=="__main__":main()
