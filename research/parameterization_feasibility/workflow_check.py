import os, sys, shutil, json, hashlib, tempfile, subprocess
from pathlib import Path
ROOT=Path("/Users/pt/Downloads/Science Fair/neuroadapt")
tmp=Path(tempfile.mkdtemp(prefix="pf_wf_"))
os.environ["NEUROADAPT_RESULTS_DIR"]=str(tmp/"results")
sys.path.insert(0,str(ROOT))
from app.core import profiles as PR, experiment_store as ES, comparison as CMP, engine_bridge as eb
pdir=tmp/"profiles"; shutil.copytree(ROOT/"profiles",pdir)
store=tmp/"results"
def fh(p): return {f.name:hashlib.sha256(f.read_bytes()).hexdigest()[:12] for f in sorted((p/"primary").glob("*.json"))}
real_before=fh(ROOT/"profiles")
ref=PR.load_reference(pdir)
print("reference config hash ok:", eb.load_engine().config_hash==eb.FROZEN_CONFIG_HASH, eb.load_engine().config_hash[:16])
print("PRIMARY_KEYS", PR.PRIMARY_KEYS)
for k in PR.PRIMARY_KEYS:
    p=PR.load_primary(k,pdir); print(k, "kind",p.kind,"editable",p.editable,"parameterized",p.parameterized,"changed_vs_ref",len(p.changed_vs_reference()),"M_bias",p.M_bias)
# independent runs, one at a time
exps={}
for k in PR.PRIMARY_KEYS:
    e=ES.run_experiment(PR.load_primary(k,pdir),store_dir=store); exps[k]=e
    print("saved",k,e.id[-16:],e.meta["comparison_group"],e.meta["status"],e.meta["record"].get("trajectory_hash_exact","?")[:16] if isinstance(e.meta["record"],dict) else "")
print("record keys:", list(exps["reference"].meta["record"].keys())[:12])
# edit BD in the temp copy (test fixture only)
snap_before={k:(store/e.id/"experiment.json").read_bytes() for k,e in exps.items()}
ser_before={k:(store/e.id/"timeseries.csv").read_bytes() for k,e in exps.items()}
files_before=fh(pdir)
bd=PR.load_primary("bd_inspired",pdir)
bd2=bd.with_values({"phi_Ca":bd.values["phi_Ca"]*1.0+0.0}) if False else bd.with_values({"tau_Ca":0.06})
PR.save_primary(bd2,confirm_overwrite=True,base=pdir)
files_after=fh(pdir)
print("profile files changed after editing BD:",[k for k in files_before if files_before[k]!=files_after[k]])
print("history dir:", sorted(x.name for x in (pdir/"primary"/"history").glob("*")))
print("ref reloaded equals reference config:", PR.load_reference(pdir).content_hash()==ref.content_hash())
print("saved experiments byte-identical after profile edit:", all((store/e.id/"experiment.json").read_bytes()==snap_before[k] and (store/e.id/"timeseries.csv").read_bytes()==ser_before[k] for k,e in exps.items()))
print("saved BD snapshot tau_Ca:", exps["bd_inspired"].meta["profile_snapshot"]["parameter_values"]["tau_Ca"], "| now saved profile:", PR.load_primary("bd_inspired",pdir).values["tau_Ca"])
# can the Reference be saved over?
try:
    PR.save_primary(PR.load_reference(pdir),confirm_overwrite=True,base=pdir); print("REFERENCE OVERWRITE ALLOWED")
except Exception as ex: print("reference overwrite refused:",type(ex).__name__,str(ex)[:90])
# run BD again (edited) and new batch
e_new=ES.run_experiment(PR.load_primary("bd_inspired",pdir),store_dir=store)
print("BD rerun new id:", e_new.id!=exps["bd_inspired"].id, "| hashes differ:", e_new.meta["record"]!=exps["bd_inspired"].meta["record"])
# retrieve in a NEW process
code=f'''
import os,sys
os.environ["NEUROADAPT_RESULTS_DIR"]={str(store)!r}
sys.path.insert(0,{str(ROOT)!r})
from app.core import experiment_store as ES, comparison as CMP
rows,probs=ES.list_experiments()
print("new process: listed",len(rows),"problems",probs)
ids,notes=CMP.latest_primary(rows); print("latest_primary ids",len(ids),notes)
cs=CMP.build_set(ids); print("comparison ok",cs.ok,"n",len(cs.experiments) if hasattr(cs,"experiments") else "?")
r=CMP.comparison_rows(cs); print("rows",len(r)); print(list(r[0].keys())[:8])
g=CMP.graph_data(cs,[k for k,_,_ in CMP.PANELS][:2]); print("graph panels",len(g))
'''
print(subprocess.run([sys.executable,"-c",code],capture_output=True,text=True,cwd=str(ROOT)).stdout)
print("real profiles dir unchanged:", fh(ROOT/"profiles")==real_before, "| real results dir exists:", (ROOT/"results").exists())
print("TMP",tmp)
