"""Parte a implementar pelo grupo. Consulte ENUNCIADO.pdf."""
from backend_api import REGISTERS, CFG, BasicBlock, Liveness
from ir import VReg

def allocate(graph, registers=REGISTERS, *, trace=None):

    pool = tuple(registers)
    k = len(pool)
    
    # criar uma copia mutavel do grafo para remover nos sem alterar o original (garante a cor)
    w_graph: dict[VReg, set[VReg]] = { lr: set(neighboors) for lr, neighboors in graph.items() }
    stack: list[VReg] = []
    
    # remove nos do grafo e empilha
    while w_graph:
        # procura no com grau residual menor que k
        low_degree_node = next(
            (lr for lr, neighbors in w_graph.items() if len(neighbors) < k),
            None,
        )

        if low_degree_node is not None:
            chosen = low_degree_node
            potential_spill = False
        else:
            # sem no grau < k: escolhe o de maior grau como condidato a spill
            chosen = max(w_graph, key=lambda lr: len(w_graph[lr]))
            potential_spill = True

        # remove no escolhido e atualiza o grau dos vizinhos 
        neighbors = w_graph.pop(chosen)
        for neighbor in neighbors:
            w_graph[neighbor].discard(chosen)

        stack.append(chosen)

        # ordem de remocao para testes, sem alterar a heuristica
        if trace is not None:
            trace.append((chosen, potential_spill))

    # desempilha e atribui cores usando o original
    allocation: dict[VReg, str | None] = {}

    while stack:
        lr = stack.pop()

        # coleta cores ocupadas pelos vizinhos originais que receberam registradores
        used_colors = {
            allocation[neighbor]
            for neighbor in graph[lr]
            if neighbor in allocation and allocation[neighbor] is not None
        }

        chosen_reg = next((reg for reg in pool if reg not in used_colors), None)
        allocation[lr] = chosen_reg

    return allocation