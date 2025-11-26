# Generador Automático de Casos de Prueba desde GLC

Este proyecto implementa un generador automático de casos de prueba a partir de una **Gramática Libre de Contexto (GLC)** para expresiones aritméticas.  

El programa:
- Carga una gramática desde un archivo de texto (`grammar.txt`).
- Genera cadenas **válidas**, **inválidas** (mediante mutaciones sintácticas) y **extremas** (más largas/profundas).
- Calcula métricas básicas sobre las cadenas generadas.
- Exporta todos los resultados en un archivo **JSON**.

Está pensado como herramienta de apoyo para cursos de teoría de la computación, compiladores y pruebas de software.

---

## Requisitos

- Python **3.11** o superior.
- No requiere librerías externas: solo se usa **std-lib** (`random`, `json`, `time`, `typing`).

---

## Archivos principales

- `generador_glc.py`  
  Contiene toda la lógica:
  - Representación de la gramática (`CFG`).
  - Derivación de cadenas válidas.
  - Mutaciones para generar cadenas inválidas.
  - Generación de casos extremos.
  - Cálculo de métricas y exportación JSON.
  - Interfaz por consola (`main()`).

- `grammar.txt`  
  Archivo de texto con la gramática de expresiones aritméticas utilizada por defecto.

---

## Formato del archivo de gramática

El archivo `grammar.txt` debe seguir estas reglas:

1. Una línea que defina el símbolo inicial:
   ```text
   START -> <SimboloInicial>
    ```

2. Reglas de producción con el formato:
    ```text
    NoTerminal -> produccion1 | produccion2 | ...
    ```

3. Los símbolos se separan por espacios.
4. Las líneas que comiencen con `#` se consideran comentarios.
5. El símbolo `ε` representa la producción vacía (epsilon), si se usa.

6. Las mutaciones sintácticas consideradas incluyen:

  - Eliminación de dígitos u operadores
  - Duplicación de operadores (p. ej., "--", "//")
  - Inserción de paréntesis extras rompiendo el balance
  - Reemplazo de operadores válidos por símbolos no reconocidos (p. ej., "@")
  - Eliminación de operadores claves (dejando expresiones incompletas)


## Ejemplo de `grammar.txt`

```text
# Gramática para expresiones aritméticas
START -> E

# Reglas de producción
E -> E + T | E - T | T
T -> T * F | T / F | T % F | F
F -> ( E ) | NUM

# Generador de números
NUM -> DIGITOS

# Un número puede tener 1 o más dígitos
DIGITOS -> DIGITO | DIGITO DIGITOS

# Dígitos del 0 al 9
DIGITO -> 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9

```

Puedes modificar esta gramática siempre que respetes el formato.

---

## Cómo ejecutar el programa

1. Clona el repositorio o descarga los archivos:
```bash 
git clone <URL_DEL_REPO>
cd <carpeta-del-repo>
```
2. Asegúrate de que `generador_glc.py` y `grammar.txt` estén en la misma carpeta.
3. Ejecuta el script:
```bash
python generador_glc.py
```
5. El programa te hará varias preguntas por consola:

    - Ruta del archivo de gramática

        -Si presionas Enter, utilizará grammar.txt por defecto.

    - Cantidad de casos VÁLIDOS a generar

        - Número de cadenas que respetan exactamente la gramática.

    - Cantidad de casos INVÁLIDOS a generar

        - Se parte de cadenas válidas y se les aplica una mutación sintáctica (borrar token, duplicar operador, operador raro, paréntesis extra).

    - Cantidad de casos EXTREMOS a generar

        - Cadenas válidas pero más largas/profundas, usando límites mayores.

    - Profundidad máxima (normal)

        - Límite de pasos de derivación para los casos válidos/invalidos (por ejemplo, 5).

    - Longitud máxima (normal)

        - Máximo de símbolos terminales permitidos en las cadenas normales.

    - Profundidad máxima EXTREMA

        - Límite superior de derivación para los casos extremos.

    - Longitud máxima EXTREMA

        - Máximo de terminales para casos extremos.

    - Nombre del archivo JSON de salida

        - Si presionas Enter, usará casos_generados.json.

Al finalizar, verás algo similar en consola:

```text
[Generando cadenas VÁLIDAS...]
  -> Listo. Tiempo total válidas: 0.0003 s

[Generando cadenas INVÁLIDAS...]
  -> Listo. Tiempo total inválidas: 0.0003 s

[Generando cadenas EXTREMAS...]
  -> Listo. Tiempo total extremas: 0.0006 s

Casos y métricas exportados a 'casos_generados.json'
Resumen de métricas:
{
  "total_cadenas": 30,
  "por_categoria": {
    "valida": 10,
    "invalida": 10,
    "extrema": 10
  },
  ...
}
```

Gracias al control de profundidad y longitud, el generador puede escalar desde expresiones simples hasta casos muy complejos (20–100+ terminales).


---

## Estructura del archivo JSON de salida

El archivo JSON contiene dos secciones principales:

- `casos`: lista con cada caso generado.

- `metricas`: resumen global del proceso.

### Ejemplo de caso válido
```json
{
  "categoria": "valida",
  "cadena": "3 0 2 - 7 7 * 3 1 / 7 * 5 9 9 + 8 8",
  "profundidad": 6,
  "longitud": 18,
  "operadores": {
    "*": 2,
    "+": 1,
    "/": 1,
    "-": 1,
    "%": 0
  },
  "tipo_mutacion": null,
  "es_extrema": false
},
```

### Ejemplo de caso inválido
```json
{
  "categoria": "invalida",
  "cadena": "8 @ 5",
  "profundidad": 2,
  "longitud": 3,
  "operadores": {
    "*": 0,
    "+": 0,
    "/": 0,
    "-": 0,
    "%": 0
  },
  "tipo_mutacion": "Se reemplazó el operador '%' por '@'",
  "es_extrema": false
},

```

### Ejemplo de caso extremo
```json
{
  "categoria": "extrema",
  "cadena": "3 1 1 + 7 / ( 1 8 0 % ( ( ( 3 / ( 4 8 / ( ( 6 6 9 / 8 6 ) ) ) ) - ( 2 + 8 % ( ( 9 0 ) ) ) ) ) )",
  "profundidad": 10,
  "longitud": 48,
  "operadores": {
    "*": 0,
    "+": 2,
    "/": 4,
    "-": 1,
    "%": 2
},
```

### Métricas globales
```json
"metricas": {
  "por_categoria": {
    "valida": 10,
    "invalida": 10,
    "extrema": 10
  },
  "distribucion_porcentual": {
    "valida": 33.33333333333333,
    "invalida": 33.33333333333333,
    "extrema": 33.33333333333333
  },
  "longitud_promedio": 21.166666666666668,
  "profundidad_maxima": 22,
  "operadores_totales": {
    "*": 30,
    "+": 37,
    "/": 26,
    "-": 26,
    "%": 27
  },
  "cantidad_mutaciones": 10,
  "tiempo_validas_s": 0.00021314620971679688,
  "tiempo_invalidas_s": 0.0003380775451660156,
  "tiempo_extremas_s": 0.00046563148498535156
}

```

Nota: Los números generados pueden tener uno o más dígitos (ej: 5, 21, 804), de acuerdo con la regla `DIGITOS -> DIGITO DIGITOS`.

---

### Personalización

- Puedes modificar la gramática en grammar.txt para adaptarla a otros lenguajes siempre que mantengas el formato.

- También puedes ajustar los límites de profundidad y longitud desde la consola para generar casos más simples o más complejos.

- El archivo JSON de salida puede ser utilizado:

    - Como conjunto de datos para pruebas unitarias.

    - Para alimentar herramientas de análisis estático o dinámico.

    - Para ejercicios de enseñanza sobre gramáticas y generación de casos.