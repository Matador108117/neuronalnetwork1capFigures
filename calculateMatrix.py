
import ast

def load_matrix_from_txt(path):
    with open(path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    lines = [ln.rstrip("\n\r") for ln in lines]
    non_empty = [ln for ln in lines if ln.strip() != ""]

    if len(non_empty) == 1:
        s = non_empty[0].strip()
        try:
            mat = ast.literal_eval(s)
        except Exception as e:
            raise ValueError(f"Error parseando archivo como lista completa: {e}\nContenido repr: {repr(s)}")
        if isinstance(mat, list) and mat and isinstance(mat[0], list):
            return [[int(x) for x in row] for row in mat]
        elif isinstance(mat, list):
            return [int(x) for x in mat]
        else:
            raise ValueError("Formato inesperado: la línea única no devolvió una lista.")

    rows = []
    for idx, raw in enumerate(non_empty):
        line = raw.strip()
        if line.endswith(","):
            line = line[:-1].rstrip()
        if not (line.startswith("[") and line.endswith("]")):
            line = "[" + line.strip("[] ") + "]"
        try:
            parsed = ast.literal_eval(line)
        except Exception as e:
            raise ValueError(
                f"Error parseando la línea {idx+1} del archivo '{path}': {e}\n"
                f"Contenido (raw): {repr(raw)}\n"
                f"Contenido (limpio): {repr(line)}"
            )
        if isinstance(parsed, list):
            try:
                parsed = [int(x) for x in parsed]
            except Exception:
                raise ValueError(f"Elementos de la fila {idx+1} no son convertibles a int: {parsed}")
            rows.append(parsed)
        else:
            raise ValueError(f"La fila {idx+1} no es una lista luego de parsear: {parsed}")

    if len(rows) == 1:
        return rows[0]
    return rows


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
    """Aplana 2D -> 1D; si ya es 1D la devuelve copia."""
    if not isinstance(m, list) or not m:
        return []
    if not isinstance(m[0], list):
        return list(m)
    out = []
    for row in m:
        out.extend(row)
    return out

def weigh_pattern_to_weights(pattern):
    """Dado un patrón (2D o 1D) construye W = p outer p (NxN)."""
    if isinstance(pattern[0], list):
        vec = flatten(deleteZeros([row[:] for row in pattern]))  # copia, normalize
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
            raise ValueError("Matrices de pesos con tamaños inconsistentes")
        for i in range(N):
            for j in range(N):
                S[i][j] += W[i][j]
    return S

def zerodiagonal(matrix):
    """Pone diagonal a 0 si es cuadrada."""
    if isinstance(matrix[0], list):
        n = len(matrix)
        if all(len(row) == n for row in matrix):
            for i in range(n):
                matrix[i][i] = 0
            return matrix
    return None

# ---------- multiplicación y transformación ----------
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
        raise ValueError("Multiplicacion no posible: inner dims no coinciden")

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
        raise ValueError("Tipos inválidos en checkpattern")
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
        transformed = funtionTrasformation(list(prod))
        print(transformed)
        if transformed == s or transformed == prev:
            return transformed
        prev = s
        s = transformed
    return s  


files = ["kanjis/agua.txt", "kanjis/arbol.txt", "kanjis/fuego.txt",
             "kanjis/montana.txt", "kanjis/rio.txt", "kanjis/sol.txt"]

patterns = []
for p in files:
    try:
        mat = load_matrix_from_txt(p)
        patterns.append(mat)
        print(f"Cargado {p}: {len(flatten(mat))} elementos")
    except Exception as e:
        print(f"Error cargando {p}: {e}")
        raise

weights = [weigh_pattern_to_weights(mat) for mat in patterns]

W_sum = sum_weights(weights)
W_sum = zerodiagonal(W_sum)
print("Matriz de pesos total (resumen):")
print(f"Dimension: {len(W_sum)}x{len(W_sum)}")

prueba = flatten(patterns[0])
prueba = deleteZeros(prueba)
print("Vector de prueba (flattened):")
print(prueba)

try:
    resultado = checkpattern(prueba, W_sum)
    print("Resultado final:")
    print(resultado)
except Exception as e:
    print("Error en checkpattern:", e)
