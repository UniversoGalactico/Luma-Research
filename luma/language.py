"""Small, non-Turing-complete experiment language. No dynamic imports or eval."""
from dataclasses import dataclass
import re
from .core import Invalid, require

FAMILIES = ('logic','causal','probability','planning','optimization','algorithms','invariants','composition','strategy','counterfactual','repair','diagnosis','scheduling','finite','induction')
FIELDS = ('seed','count','difficulty','max_attempts','max_per_structure','holdout','eval_percent','selection','pool_factor','coverage')
@dataclass(frozen=True)
class Experiment:
    families: tuple[str,...]
    seed: int
    count: int
    difficulty: str
    max_attempts: int
    max_per_structure: int
    holdout: tuple[str,...]
    eval_percent: int
    selection: str
    pool_factor: int
    coverage: str

def parse(source: str) -> Experiment:
    require(len(source.encode()) <= 32768, 'source exceeds 32 KiB')
    imports=[]; fields={}; name=None; ended=False
    for num,line in enumerate(source.splitlines(),1):
        line=line.split('#',1)[0].strip()
        if not line: continue
        try:
            require(not ended, 'content after end')
            m=re.fullmatch(r'import ([a-z]+)',line)
            if m:
                require(name is None,'imports must precede experiment')
                f=m[1]; require(f in FAMILIES and f not in imports, 'unknown or duplicate import')
                imports.append(f); continue
            m=re.fullmatch(r'experiment ([A-Za-z][A-Za-z0-9_]{0,63}):',line)
            if m:
                require(name is None and bool(imports),'experiment requires imports, exactly once')
                name=m[1]; continue
            require(name is not None, 'expected import or experiment')
            if line=='end': ended=True; continue
            m=re.fullmatch(r'([a-z_]+)\s*=\s*([a-z0-9_, ]+)',line)
            require(m is not None,'expected field = value or end')
            key,val=m[1],m[2].strip()
            require(key in FIELDS and key not in fields,'unknown or duplicate field')
            fields[key]=val
        except Invalid as e:
            raise Invalid(f'line {num}: {e}') from e
    require(ended and name is not None,'missing experiment or end')
    require('seed' in fields and 'count' in fields,'seed and count required')
    def number(key, default, lo, hi):
        v=fields.get(key,str(default)); require(bool(re.fullmatch(r'[0-9]{1,12}',v)),f'{key}: integer required')
        i=int(v); require(lo<=i<=hi,f'{key}: out of range [{lo},{hi}]'); return i
    seed=number('seed',0,0,999999999999); count=number('count',0,1,10000)
    difficulty=fields.get('difficulty','mixed'); require(difficulty in ('easy','medium','hard','mixed'),'invalid difficulty')
    h=fields.get('holdout','none'); holdout=() if h=='none' else tuple(v.strip() for v in h.split(','))
    require(len(set(holdout))==len(holdout) and set(holdout)<=set(imports),'invalid holdout')
    require(set(holdout)!=set(imports),'at least one training family required')
    selection=fields.get('selection','balanced'); require(selection in ('first','balanced','stratified'),'invalid selection')
    coverage=fields.get('coverage','report'); require(coverage in ('report','strict'),'invalid coverage')
    return Experiment(tuple(sorted(imports)),seed,count,difficulty,number('max_attempts',20,1,200),number('max_per_structure',2,1,20),tuple(sorted(holdout)),number('eval_percent',20,0,50),selection,number('pool_factor',3,1,8),coverage)
