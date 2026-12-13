"""Independent standard-library checker for extraction witnesses."""
def verify_extraction(n, edges, receipt):
    from collections import Counter
    if type(n) is not int or n<0:
        raise ValueError("invalid size")
    edges=tuple(tuple(e) for e in edges)
    if list(edges)!=sorted(set(edges)) or any(
            len(e)!=6 or tuple(sorted(set(e)))!=e or
            any(type(i) is not int or not 0<=i<n for i in e) for e in edges):
        raise ValueError("invalid canonical family")
    cap,target=receipt["cap"],receipt["target"]
    Z=receipt["deleted"];chosen=receipt["selected"]
    if (type(cap) is not int or cap<1 or type(target) is not int or target<0
            or not isinstance(Z,list) or any(type(i) is not int or not 0<=i<n for i in Z)
            or Z!=sorted(set(Z))
            or not isinstance(chosen,list) or any(type(i) is not int or not 0<=i<len(edges) for i in chosen)
            or chosen!=sorted(set(chosen)) or len(chosen)>target):
        raise ValueError("invalid certificate metadata")
    removed=set(Z); selected=set(chosen)
    if any(removed.intersection(edges[j]) for j in chosen):
        raise ValueError("deleted owner selected")
    degree=Counter(i for j in chosen for i in edges[j])
    loads=[degree[i] for i in range(n)]
    sat={i for i,v in degree.items() if v==cap}
    if (max(loads,default=0)>cap or receipt["loads"]!=loads
            or receipt["saturated"]!=sorted(sat) or sum(loads)!=6*len(chosen)
            or cap*len(sat)>6*len(chosen)):
        raise ValueError("capacity or saturation mismatch")
    status="TARGET_REACHED" if len(chosen)==target else "MAXIMAL_SHORTFALL"
    if receipt["status"]!=status:
        raise ValueError("false status")
    if status=="MAXIMAL_SHORTFALL" and any(
            j not in selected and not (removed|sat).intersection(e) for j,e in enumerate(edges)):
        raise ValueError("nonmaximal shortfall")
    return len(chosen)
