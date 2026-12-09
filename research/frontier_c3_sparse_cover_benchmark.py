"""Sequential same-runner native benchmark; timings are observations, not gates."""
import json
import os
import platform
from pathlib import Path
import statistics
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter_ns

from frontier_c3_marginal_codegrees import compile_native as compile893
from frontier_c3_marginal_high_cover import compile_native as compile895
from frontier_c3_minimal_cover import compile_native as compile897
from frontier_c3_sparse_cover_cost import compile_native as compile_sparse
from frontier_c3_w38_progressive import frozen
from frontier_c3_compressed_index import geometry_text


def benchmark():
    g,I=frozen()
    result={"platform":platform.platform(),"cpu":platform.processor(),
            "compiler":subprocess.check_output(["g++","--version"],text=True).splitlines()[0],
            "repeats":5,"warmups":1,"timed_scope":"native process including index construction and output",
            "cases":[]}
    with TemporaryDirectory() as work:
        exes={"893":(compile893(work),[]),"895":(compile895(work),["0"]),
              "897":(compile897(work),["0"]),"sparse":(compile_sparse(work),["0","100000000"])}
        names=list(exes)
        for n in (425,768):
            lines=geometry_text(g,range(n+1)).splitlines()
            data=(lines[0]+f" {g['aP']}\n"+"\n".join(lines[1:])+"\n"+
                  " ".join(map(str,I[:n]))+"\n").encode()
            expected=None; samples={name:[] for name in names}
            for repeat in range(-1,5):
                order=names if repeat<0 else names[repeat%4:]+names[:repeat%4]
                if repeat==4:order=list(reversed(order))
                for name in order:
                    exe,args=exes[name]
                    start=perf_counter_ns()
                    p=subprocess.run([str(exe),"600000","2000000000","10000000",*args],
                                     input=data,capture_output=True,check=True,timeout=180)
                    elapsed=perf_counter_ns()-start
                    lines=p.stdout.decode().splitlines()
                    if not lines or not lines[0].startswith("COMPLETE "):raise ArithmeticError("benchmark incomplete")
                    row=sorted(lines[1:])
                    if expected is None:expected=row
                    elif row!=expected:raise ArithmeticError("benchmark differential")
                    if repeat>=0:samples[name].append(elapsed/1e6)
            case={"n":n,"samples_ms":samples,
                  "median_ms":{k:statistics.median(v) for k,v in samples.items()},
                  "min_ms":{k:min(v) for k,v in samples.items()},
                  "max_ms":{k:max(v) for k,v in samples.items()}}
            result["cases"].append(case)
            print("BENCH",json.dumps(case),flush=True)
    return result


if __name__=="__main__":
    z=benchmark()
    out=Path("frontier-output");out.mkdir(exist_ok=True)
    (out/"sparse-cover-benchmark.json").write_text(json.dumps(z,indent=2)+"\n")
