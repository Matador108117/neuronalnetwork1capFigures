
import ast

def load_matrix_from_txt(path):
    mat = []
    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line:
                continue
            if "," in line:
                parts = [p.strip() for p in line.split(",") if p.strip() != ""]
            else:
                parts = [p.strip() for p in line.split() if p.strip() != ""]
            row = [int(x) for x in parts]
            mat.append(row)
    return mat


def deleteZeros(matrix):
    if not isinstance(matrix, list) or not matrix:
        return matrix
    if not isinstance(matrix[0], list):
        return [-1 if x == 0 else x for x in matrix]
    for i in range(len(matrix)):
        for j in range(len(matrix[i])):
            if matrix[i][j] == 0:
                matrix[i][j] = -1
    return matrix

def flatten(m):
    if not isinstance(m, list) or not m:
        return []
    if not isinstance(m[0], list):
        return list(m)
    out = []
    for row in m:
        out.extend(row)
    return out

def weigh_pattern_to_weights(pattern):
    if isinstance(pattern[0], list):
        vec = flatten(deleteZeros([row[:] for row in pattern]))  
    else:
        vec = deleteZeros(list(pattern))
    N = len(vec)
    W = [[0]*N for _ in range(N)]
    for i in range(N):
        for j in range(N):
            W[i][j] = vec[i] * vec[j]
    return W

def sum_weights(list_of_weights):
    if not list_of_weights:
        return None
    N = len(list_of_weights[0])
    S = [[0]*N for _ in range(N)]
    for W in list_of_weights:
        if len(W) != N or any(len(row) != N for row in W):
            return None
        for i in range(N):
            for j in range(N):
                S[i][j] += W[i][j]
    return S

def zerodiagonal(matrix):
    if isinstance(matrix[0], list):
        n = len(matrix)
        if all(len(row) == n for row in matrix):
            for i in range(n):
                matrix[i][i] = 0
            return matrix
    return None

def mulMatrix(A, B):
    A_is_vec = not isinstance(A[0], list)
    B_is_vec = not isinstance(B[0], list)

    if A_is_vec:
        A = [A]
    if B_is_vec:
        B = [[x] for x in B]

    m, n = len(A), len(A[0])
    n2, p = len(B), len(B[0])
    if n != n2:
        raise ValueError("Multiplicacion no posible")

    C = []
    for i in range(m):
        fila = []
        for j in range(p):
            s = 0
            for k in range(n):
                s += A[i][k] * B[k][j]
            fila.append(s)
        C.append(fila)

    if A_is_vec and B_is_vec:
        return C[0][0]
    if A_is_vec and not B_is_vec:
        return C[0]
    if not A_is_vec and B_is_vec:
        return [row[0] for row in C]
    return C

def funtionTrasformation(matrix):
    if isinstance(matrix[0], list):
        for i in range(len(matrix)):
            for j in range(len(matrix[i])):
                if matrix[i][j] > 0:
                    matrix[i][j] = 1
                elif matrix[i][j] < 0:
                    matrix[i][j] = -1
        return matrix
    for i in range(len(matrix)):
        if matrix[i] > 0:
            matrix[i] = 1
        elif matrix[i] < 0:
            matrix[i] = -1
    return matrix


def checkpattern(state_vec, weight_matrix, max_iters=1000):
    if not isinstance(state_vec, list) or not isinstance(weight_matrix, list):
       return None
    s = list(state_vec)
    if isinstance(weight_matrix[0], list):
        N = len(weight_matrix)
        if len(s) != N:
            raise ValueError(f"Dimensiones no coinciden: state len {len(s)} vs W {N}x{N}")
    else:
        raise ValueError("weight_matrix debe ser 2D")
    prev = None
    for it in range(max_iters):
        prod = mulMatrix(s, weight_matrix)     
        print("intento:",it)
        print(prod)
        transformed = funtionTrasformation(list(prod))
        print(transformed)
        if transformed == s or transformed == prev:
            print("final\n",transformed)
            return transformed
        prev = s
        s = transformed
    print("final\n",transformed)
    return s  


files = ["kanjis/agua.txt", "kanjis/arbol.txt", "kanjis/fuego.txt",
             "kanjis/montana.txt", "kanjis/rio.txt", "kanjis/sol.txt"]

patterns = []
for p in files:
    try:
        mat = load_matrix_from_txt(p)
        patterns.append(mat)
    except Exception as e:
        raise

weights = []
for mat in patterns:
    resultado = weigh_pattern_to_weights(mat)
    weights.append(resultado)

W_sum = sum_weights(weights)
W_sum = zerodiagonal(W_sum)
prueba = flatten(patterns[0])
prueba = deleteZeros(prueba)
print("prueba de calculo",prueba) # 0 es "agua" en los archivos txt


try:
    resultado = checkpattern(prueba, W_sum)
    print("Resultado final:")
    print(resultado)
except Exception as e:
    print("Error en checkpattern:", e)
