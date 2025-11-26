import random
import json
import time
from typing import Dict, List, Tuple, Any
from collections import deque

# =========================
#   Representación Gramática
# =========================

NonTerminal = str
Symbol = str
Production = List[Symbol]
Grammar = Dict[NonTerminal, List[Production]]

class CFG:
    def __init__(self, start_symbol: NonTerminal, rules: Grammar):
        self.start_symbol = start_symbol
        self.rules = rules

    def is_nonterminal(self, symbol: Symbol) -> bool:
        return symbol in self.rules

    def get_productions(self, nonterminal: NonTerminal) -> List[Production]:
        return self.rules.get(nonterminal, [])


def load_grammar(path: str) -> CFG:
    rules: Grammar = {}
    start_symbol: NonTerminal | None = None

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue

            # START -> E
            if line.startswith("START"):
                parts = line.split()
                if len(parts) != 3 or parts[1] != "->":
                    raise ValueError("Línea START mal formada. Use: START -> E")
                start_symbol = parts[2]
                continue

            # Reglas normales: E -> E + T | T
            if "->" not in line:
                continue

            left, right = line.split("->")
            left = left.strip()
            right = right.strip()

            productions_str = [p.strip() for p in right.split("|")]
            prods: List[Production] = []
            for prod in productions_str:
                if prod == "ε":  # epsilon
                    prods.append([])
                else:
                    prods.append(prod.split())

            if left not in rules:
                rules[left] = []
            rules[left].extend(prods)

    if start_symbol is None:
        raise ValueError("Debe definir START -> <SimboloInicial> en el archivo de gramática.")

    return CFG(start_symbol, rules)


# =========================
#   Configuración generación
# =========================

class GenerationConfig:
    def __init__(self, max_depth: int = 5, max_length: int = 30):
        self.max_depth = max_depth
        self.max_length = max_length


def is_fully_derived(cfg: CFG, form: List[Symbol]) -> bool:
    return all(not cfg.is_nonterminal(s) for s in form)


def length_of_terminals(cfg: CFG, form: List[Symbol]) -> int:
    return sum(1 for s in form if not cfg.is_nonterminal(s))


# =========================
#   Generador específico de expresiones aritméticas
# =========================

def generar_numero_tokens(min_digitos: int = 1, max_digitos: int = 3) -> List[str]:
    """Genera un número como secuencia de dígitos (tokens separados)."""
    n = random.randint(min_digitos, max_digitos)
    return [str(random.randint(0, 9)) for _ in range(n)]


def generar_factor(max_depth: int, max_length: int, longitud_actual: int) -> List[str]:
    """
    Genera un factor:
      - NUM (uno o más dígitos), o
      - ( EXPRESION ) si hay profundidad suficiente.
    """
    # Si no hay mucha profundidad disponible, no generamos paréntesis.
    puede_paréntesis = max_depth > 0 and longitud_actual + 3 <= max_length  # '(' expr ')'

    if puede_paréntesis and random.random() < 0.3:
        # Generar una subexpresión entre paréntesis
        interior = generar_expresion(max_depth - 1, max_length - 2)  # restamos '(' y ')'
        return ["("] + interior + [")"]
    else:
        # Generar solo un número
        return generar_numero_tokens()


def generar_termino(max_depth: int, max_length: int) -> List[str]:
    """
    Genera un término: F ( (*|/|%) F )*
    """
    tokens = generar_factor(max_depth, max_length, longitud_actual=0)

    depth_restante = max_depth
    while depth_restante > 0 and len(tokens) + 2 <= max_length and random.random() < 0.4:
        op = random.choice(["*", "/", "%"])
        derecha = generar_factor(depth_restante - 1, max_length, longitud_actual=len(tokens) + 1)
        tokens.append(op)
        tokens.extend(derecha)
        depth_restante -= 1

    return tokens


def generar_expresion(max_depth: int, max_length: int) -> List[str]:
    """
    Genera una expresión: T ( (+|-) T )*
    Asegura, en lo posible, que haya al menos un operador en la expresión.
    """
    tokens = generar_termino(max_depth, max_length)
    depth_restante = max_depth

    tiene_operador = any(t in OPERADORES for t in tokens)

    # Agregamos más términos con + o - mientras haya "presupuesto" de longitud y profundidad
    while depth_restante > 0 and len(tokens) + 2 <= max_length and random.random() < 0.6:
        op = random.choice(["+", "-"])
        derecha = generar_termino(depth_restante - 1, max_length - (len(tokens) + 1))
        tokens.append(op)
        tokens.extend(derecha)
        depth_restante -= 1
        tiene_operador = True

    # Si todavía no hay ningún operador, forzamos uno (si hay espacio)
    if not tiene_operador and len(tokens) + 2 <= max_length:
        op = random.choice(list(OPERADORES))
        derecha = generar_termino(max(1, depth_restante - 1), max_length - (len(tokens) + 1))
        tokens.append(op)
        tokens.extend(derecha)
        tiene_operador = True

    return tokens


def generate_valid_string(cfg: CFG, config: GenerationConfig) -> Tuple[str, int, int]:
    """
    Genera una cadena válida usando un generador específico de expresiones
    aritméticas basado en la gramática del archivo `grammar.txt`.

    Retorna:
      - cadena final (str)
      - profundidad aproximada (int)
      - longitud en símbolos terminales (int)
    """
    # Usamos max_depth y max_length como "presupuesto" de complejidad / tamaño.
    tokens = generar_expresion(config.max_depth, config.max_length)

    final_str = " ".join(tokens)
    final_len = len(tokens)

    # Profundidad aproximada: número de operadores + 1 (no es exacta, pero sirve como métrica)
    depth_aprox = sum(1 for t in tokens if t in OPERADORES) + 1

    return final_str, depth_aprox, final_len



# =========================
#   Mutaciones para inválidas
# =========================

OPERADORES = {"+", "-", "*", "/", "%"}

def mutate_invalid(expr: str) -> Tuple[str, str]:
    """
    Recibe una cadena válida (tokens separados por espacio) y
    aplica una mutación sintáctica simple para volverla inválida.
    Retorna:
      - nueva expresión (str)
      - descripción de la mutación (str)
    """
    tokens = expr.split()
    if not tokens:
        return expr, "No se pudo mutar (cadena vacía)"

    mut_type = random.choice(
        ["borrar_token", "operador_raro", "paréntesis_extra", "duplicar_operador"]
    )

    if mut_type == "borrar_token" and len(tokens) > 1:
        idx = random.randrange(len(tokens))
        borrado = tokens[idx]
        del tokens[idx]
        desc = f"Se eliminó el token '{borrado}' en posición {idx}"

    elif mut_type == "operador_raro":
        # Reemplazar un operador por un símbolo extraño
        idxs = [i for i, t in enumerate(tokens) if t in OPERADORES]
        if idxs:
            idx = random.choice(idxs)
            original = tokens[idx]
            tokens[idx] = "@"
            desc = f"Se reemplazó el operador '{original}' por '@'"
        else:
            # Si no hay operadores, borramos un token
            idx = random.randrange(len(tokens))
            borrado = tokens[idx]
            del tokens[idx]
            desc = f"No había operadores; se eliminó el token '{borrado}'"

    elif mut_type == "paréntesis_extra":
        # Agregar un paréntesis de cierre al final
        tokens.append(")")
        desc = "Se agregó un paréntesis de cierre extra al final"

    elif mut_type == "duplicar_operador":
        idxs = [i for i, t in enumerate(tokens) if t in OPERADORES]
        if idxs:
            idx = random.choice(idxs)
            tokens.insert(idx, tokens[idx])  # duplica
            desc = f"Se duplicó el operador '{tokens[idx]}' en posición {idx}"
        else:
            tokens.append("+")
            desc = "No había operadores; se agregó un operador '+' extra"
    else:
        desc = "Mutación no aplicada (caso inesperado)"

    return " ".join(tokens), desc


# =========================
#   Casos extremos
# =========================

def generate_extreme_string(cfg: CFG, base_depth: int, base_length: int) -> Tuple[str, int, int]:
    """
    Genera una cadena 'extrema' usando límites altos de profundidad/longitud.
    """
    config = GenerationConfig(max_depth=base_depth, max_length=base_length)
    return generate_valid_string(cfg, config)


# =========================
#   Métricas y JSON
# =========================

def contar_operadores(expr: str) -> Dict[str, int]:
    tokens = expr.split()
    conteo = {op: 0 for op in OPERADORES}
    for t in tokens:
        if t in conteo:
            conteo[t] += 1
    return conteo


def calcular_metricas(casos: List[Dict[str, Any]]) -> Dict[str, Any]:
    total = len(casos)
    por_categoria = {}
    longitudes: List[int] = []
    profundidades: List[int] = []
    operadores_total = {op: 0 for op in OPERADORES}
    mutaciones = 0

    for c in casos:
        cat = c["categoria"]
        por_categoria[cat] = por_categoria.get(cat, 0) + 1

        longitudes.append(c["longitud"])
        profundidades.append(c["profundidad"])

        for op in OPERADORES:
            operadores_total[op] += c["operadores"][op]

        if c.get("tipo_mutacion"):
            mutaciones += 1

    dist_porcentual = {
        cat: (count / total * 100.0) if total > 0 else 0.0
        for cat, count in por_categoria.items()
    }

    metricas = {
        "total_cadenas": total,
        "por_categoria": por_categoria,
        "distribucion_porcentual": dist_porcentual,
        "longitud_promedio": (sum(longitudes) / len(longitudes)) if longitudes else 0,
        "profundidad_maxima": max(profundidades) if profundidades else 0,
        "operadores_totales": operadores_total,
        "cantidad_mutaciones": mutaciones,
    }
    return metricas


def exportar_json(casos: List[Dict[str, Any]], metricas: Dict[str, Any], archivo: str) -> None:
    data = {
        "casos": casos,
        "metricas": metricas,
    }
    with open(archivo, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# =========================
#   Helper para lectura robusta de enteros
# =========================

MIN_DEPTH_NORMAL = 7
MIN_LEN_NORMAL = 5
MIN_DEPTH_EXTREME = 12
MIN_LEN_EXTREME = 20

def ask_int_with_min(prompt: str, default: int, min_value: int, context: str) -> int:
    """
    Pide un entero por consola, permite valor por defecto y fuerza un mínimo recomendado.
    """
    while True:
        raw = input(f"{prompt} (mínimo recomendado: {min_value}, por defecto: {default}): ").strip()
        if not raw:
            value = default
        else:
            try:
                value = int(raw)
            except ValueError:
                print("  [Error] Debe ingresar un número entero. Intente nuevamente.")
                continue

        if value < min_value:
            print(
                f"  [Aviso] El valor ingresado para {context} ({value}) es menor al mínimo "
                f"recomendado ({min_value}). Se ajustará automáticamente a {min_value}."
            )
            value = min_value
        return value


# =========================
#   Interfaz por consola
# =========================

def main():
    print("=== Generador Automático de Casos de Prueba desde GLC ===")
    grammar_path = input("Ruta del archivo de gramática (por defecto: grammar.txt): ").strip()
    if not grammar_path:
        grammar_path = "grammar.txt"

    cfg = load_grammar(grammar_path)
    print(f"Gramática cargada. Símbolo inicial: {cfg.start_symbol}")

    # Parámetros de cantidades
    n_validas = ask_int_with_min(
        "Cantidad de casos VÁLIDOS a generar",
        default=10,
        min_value=1,
        context="cantidad de casos válidos"
    )
    n_invalidas = ask_int_with_min(
        "Cantidad de casos INVÁLIDOS a generar",
        default=10,
        min_value=0,
        context="cantidad de casos inválidos"
    )
    n_extremas = ask_int_with_min(
        "Cantidad de casos EXTREMOS a generar",
        default=5,
        min_value=0,
        context="cantidad de casos extremos"
    )

    # Parámetros de configuración (con mínimos recomendados)
    max_depth_normal = ask_int_with_min(
        "Profundidad máxima (normal), p.ej. 7",
        default=10,
        min_value=MIN_DEPTH_NORMAL,
        context="profundidad normal"
    )
    max_len_normal = ask_int_with_min(
        "Longitud máxima (normal), p.ej. 20",
        default=20,
        min_value=MIN_LEN_NORMAL,
        context="longitud normal"
    )

    max_depth_extremo = ask_int_with_min(
        "Profundidad máxima EXTREMA, p.ej. 15",
        default=20,
        min_value=MIN_DEPTH_EXTREME,
        context="profundidad extrema"
    )
    max_len_extremo = ask_int_with_min(
        "Longitud máxima EXTREMA, p.ej. 40",
        default=40,
        min_value=MIN_LEN_EXTREME,
        context="longitud extrema"
    )

    archivo_salida = input("Nombre archivo JSON de salida (por defecto: casos_generados.json): ").strip()
    if not archivo_salida:
        archivo_salida = "casos_generados.json"

    casos: List[Dict[str, Any]] = []

    # ----- VÁLIDAS -----
    print("\n[Generando cadenas VÁLIDAS...]")
    config_normal = GenerationConfig(max_depth=max_depth_normal, max_length=max_len_normal)

    t0 = time.time()
    for _ in range(n_validas):
        expr, depth, length = generate_valid_string(cfg, config_normal)
        ops = contar_operadores(expr)
        casos.append({
            "categoria": "valida",
            "cadena": expr,
            "profundidad": depth,
            "longitud": length,
            "operadores": ops,
            "tipo_mutacion": None,
            "es_extrema": False,
        })
    t_validas = time.time() - t0
    print(f"  -> Listo. Tiempo total válidas: {t_validas:.4f} s")

    # ----- INVÁLIDAS -----
    print("\n[Generando cadenas INVÁLIDAS...]")
    t0 = time.time()
    for _ in range(n_invalidas):
        expr_valida, depth, length = generate_valid_string(cfg, config_normal)
        expr_invalida, desc_mut = mutate_invalid(expr_valida)
        ops = contar_operadores(expr_invalida)
        casos.append({
            "categoria": "invalida",
            "cadena": expr_invalida,
            "profundidad": depth,
            "longitud": len(expr_invalida.split()),
            "operadores": ops,
            "tipo_mutacion": desc_mut,
            "es_extrema": False,
        })
    t_invalidas = time.time() - t0
    print(f"  -> Listo. Tiempo total inválidas: {t_invalidas:.4f} s")

    # ----- EXTREMAS -----
    print("\n[Generando cadenas EXTREMAS...]")
    t0 = time.time()
    config_extrema = GenerationConfig(max_depth=max_depth_extremo, max_length=max_len_extremo)
    for _ in range(n_extremas):
        expr, depth, length = generate_valid_string(cfg, config_extrema)
        ops = contar_operadores(expr)
        casos.append({
            "categoria": "extrema",
            "cadena": expr,
            "profundidad": depth,
            "longitud": length,
            "operadores": ops,
            "tipo_mutacion": None,
            "es_extrema": True,
        })
    t_extremas = time.time() - t0
    print(f"  -> Listo. Tiempo total extremas: {t_extremas:.4f} s")

    # ----- Métricas y exportación -----
    metricas = calcular_metricas(casos)
    # Agregamos tiempo como métricas extra
    metricas["tiempo_validas_s"] = t_validas
    metricas["tiempo_invalidas_s"] = t_invalidas
    metricas["tiempo_extremas_s"] = t_extremas

    exportar_json(casos, metricas, archivo_salida)
    print(f"\nCasos y métricas exportados a '{archivo_salida}'")
    print("Resumen de métricas:")
    print(json.dumps(metricas, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
