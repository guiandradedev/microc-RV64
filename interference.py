"""Parte a implementar pelo grupo. Consulte ENUNCIADO.pdf."""
from backend_api import REGISTERS, CFG, BasicBlock, Liveness, CFG, InstructionLiveness
from ir import Move, VReg, defs

Point = tuple[int, str, VReg]

def build_interference(cfg: CFG, points: InstructionLiveness, ranges: dict[Point, VReg]):

    graph: dict[VReg, set[VReg]] = {lr: set() for lr in ranges.values()}
    
    def add_edge(u: VReg, v: VReg) -> None:
        if u != v:
            graph[u].add(v)
            graph[v].add(u)

    instructions = cfg.function.instructions
    if not instructions:
        return graph
        
    if cfg.entry is not None:
        entry_idx = cfg.blocks[cfg.entry].start
        entry_lrs = list(
            {ranges[(entry_idx, "before", vreg)] for vreg in points.before.get(entry_idx, ())}
        )
        for i in range(len(entry_lrs)):
            for j in range(i + 1, len(entry_lrs)):
                add_edge(entry_lrs[i], entry_lrs[j])
    
    for idx, ins in enumerate(instructions):
        defined = defs(ins)
        if not defined:
            continue

        after_vregs = points.after.get(idx, ())
        copy_src_lr = (
            ranges.get((idx, "before", ins.src)) if isinstance(ins, Move) else None
        )

        for d in defined:
            def_lr = ranges[(idx, "after", d)]
            for vreg in after_vregs:
                live_lr = ranges[(idx, "after", vreg)]
                if live_lr == def_lr or live_lr == copy_src_lr:
                    continue
                add_edge(def_lr, live_lr)

    return graph