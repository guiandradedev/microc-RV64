"""Construa os LRs globais da função. Consulte ENUNCIADO.pdf."""

from backend_api import CFG, InstructionLiveness
from ir import VReg, defs

# cada ponto uma tupla, identificando o index da instrucao, a fase (before ou after) e o VReg original
Point = tuple[int, str, VReg]

def build_live_ranges(cfg: CFG, points: InstructionLiveness):
    
    # transforma vivacidade por instrucao em intervalos de vivacidade globais
    # descobre quais ocorrencias de um mesmo VReg realmente carregam o mesmo valor 
    
    instructions = cfg.function.instructions
    if not instructions:
        return {}
    
    graph: dict[Point, set[Point]] = {}
    
    
    def add_point(p: Point) -> None:
        graph.setdefault(p, set())
        
    def connect(a: Point, b: Point) -> None:
        graph.setdefault(a, set()).add(b)
        graph.setdefault(b, set()).add(a)
    
    # cria os vertices e arestas atraves da instrucao
    for index, instruction in enumerate(instructions):
        before_set = points.before.get(index, set())        # valores que precisam estar vivos/disponiveis para a leitura antes de index executar
        after_set = points.after.get(index, set())          # valores que continuam necessarios apos index
        def_set = defs(instruction)
        
        for vreg in before_set:
            add_point((index, "before", vreg))
        for vreg in after_set:
            add_point((index, "after", vreg))
        for vreg in def_set:
            add_point((index, "after", vreg))

        for vreg in (before_set & after_set) - def_set:
            connect((index, "before", vreg), (index, "after", vreg))
    # dois pontos sao ligados por uma aresta sempre que o valor de um VReg continua de um ponto a outro sem ser reescrito
            
    # cria as arestas entre instrucoes consecutivas e nas transicoes do CFG
    for block in cfg.blocks.values():
        for idx in range(block.start, block.stop - 1):
            for vreg in points.after[idx] & points.before[idx + 1]:
                connect((idx, "after", vreg), (idx + 1, "before", vreg))

        last_idx = block.stop - 1
        last_after = points.after[last_idx]
        for succ_id in block.successors:
            first_idx = cfg.blocks[succ_id].start
            for vreg in last_after & points.before[first_idx]:
                connect((last_idx, "after", vreg), (first_idx, "before", vreg))
                
    # encontra os componentes conexos com DFS interativa e atribui um LR a cada um
    owner = cfg.function.function
    ranges: dict[Point, VReg] = {}
    next_id = 0

    for start_point in graph:
        if start_point in ranges:
            continue

        lr = VReg(owner=owner, id=next_id)
        next_id += 1

        stack = [start_point]
        ranges[start_point] = lr

        while stack:
            current = stack.pop()
            for neighbor in graph[current]:
                if neighbor not in ranges:
                    ranges[neighbor] = lr
                    stack.append(neighbor)

    return ranges
        
        
        