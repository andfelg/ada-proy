# Proyecto ADA – Análisis y Diseño de Algoritmos

## 1. Descripción

Proyecto académico desarrollado para la asignatura **Análisis y Diseño de Algoritmos**. Su propósito es construir una aplicación que resuelva los requerimientos planteados para el área de geometría de grado séptimo: identificar figuras geométricas a partir de conjuntos de puntos en el plano cartesiano, calcular sus áreas, contabilizarlas, ordenarlas y representarlas gráficamente.

La aplicación reconoce cuadrados, rectángulos, triángulos acutángulos y triángulos rectángulos. La detección geométrica y el ordenamiento se realizan mediante algoritmos implementados en el proyecto; la interfaz gráfica se construye con Tkinter.

## 2. Objetivos

- Procesar varias listas de puntos cartesianos.
- Identificar cuadrados, rectángulos, triángulos acutángulos y triángulos rectángulos.
- Evitar que un cuadrado se contabilice también como rectángulo.
- Calcular el área de cada figura detectada.
- Contabilizar las figuras por tipo y presentar un resumen.
- Ordenar las figuras de menor a mayor área mediante Merge Sort.
- Mostrar las listas de puntos, las figuras y sus datos en una interfaz gráfica.

## 3. Tecnologías y herramientas

- **Python 3:** lenguaje de programación.
- **Tkinter:** biblioteca de Python utilizada para construir la interfaz gráfica y el plano cartesiano.
- **unittest:** biblioteca estándar utilizada para las pruebas automatizadas.
- **Git y GitHub:** control de versiones y alojamiento del repositorio.

No se requiere Matplotlib para la visualización actual: el plano cartesiano se dibuja mediante los componentes gráficos de Tkinter.

## 4. Organización del proyecto

```text
ada-proy/
├── main.py
├── README.md
├── src/
│   ├── classes/
│   │   └── Figura.py
│   ├── comp/
│   │   └── menu.py
│   └── func/
│       ├── area.py
│       ├── rect.py
│       ├── square.py
│       └── triangle.py
└── tests/
    ├── test_algoritmos_geometricos.py
    └── test_integracion.py
```

### Responsabilidades principales

| Archivo | Responsabilidad |
|---|---|
| `main.py` | Define las listas de demostración, coordina la detección y abre la aplicación. |
| `src/classes/Figura.py` | Define la estructura de los objetos figura. |
| `src/func/rect.py` | Detecta rectángulos. |
| `src/func/square.py` | Detecta cuadrados. |
| `src/func/triangle.py` | Detecta y clasifica triángulos acutángulos y rectángulos. |
| `src/func/area.py` | Calcula áreas y ordena figuras mediante Merge Sort. |
| `src/comp/menu.py` | Prepara los datos, agrupa las figuras y construye la interfaz Tkinter. |
| `tests/` | Contiene pruebas unitarias y de integración. |

## 5. Datos de entrada y reglas geométricas

Cada punto se representa mediante un par de coordenadas `(x, y)`. Las listas de demostración contienen coordenadas enteras y pueden incluir valores positivos, negativos y cero.

Los algoritmos eliminan puntos repetidos antes de evaluar las combinaciones. Para las figuras detectadas se consideran combinaciones de tres puntos (triángulos) o cuatro puntos (cuadrados y rectángulos).

**Precisión numérica:** las comparaciones geométricas utilizan igualdad exacta en determinadas condiciones, por ejemplo, al comparar distancias al cuadrado. Por ello, la demostración y las pruebas se basan en coordenadas enteras. Las coordenadas decimales pueden requerir una estrategia de tolerancia numérica antes de considerarse entradas confiables.

## 6. Algoritmos y decisiones de diseño

1. **Detección de rectángulos:** evalúa combinaciones de cuatro puntos y utiliza las propiedades de las diagonales para reconocer rectángulos.
2. **Detección de cuadrados:** comprueba las propiedades de las diagonales y la perpendicularidad correspondiente.
3. **Detección de triángulos:** evalúa combinaciones de tres puntos y compara los cuadrados de sus lados para clasificarlos.
4. **Cálculo de áreas:** utiliza fórmulas geométricas basadas en las coordenadas de los vértices.
5. **Conteo:** agrupa las figuras detectadas por categoría.
6. **Ordenamiento:** aplica Merge Sort para ordenar las figuras por área ascendente. El algoritmo es estable: cuando dos figuras tienen la misma área, conserva su orden de llegada.
7. **Presentación:** convierte los objetos `Figura` en elementos preparados para la interfaz y muestra los datos en las pantallas y el plano cartesiano.

### Decisiones adoptadas

| Aspecto | Decisión |
|---|---|
| Clasificación de cuadrados | Exclusiva: no se contabilizan nuevamente como rectángulos. |
| Detección | Evaluar las combinaciones válidas de puntos. |
| Ordenamiento | Merge Sort implementado en el proyecto. |
| Criterio de ordenamiento | Área de menor a mayor. |
| Áreas iguales | Se conserva el orden de llegada mediante un ordenamiento estable. |
| Visualización | Tkinter. |

## 7. Ejecución de la aplicación

Desde la raíz del repositorio, ejecutar:

```bash
python3 main.py
```

La aplicación utiliza las cuatro listas definidas en `main.py`. En la demostración actual contienen 5, 8, 6 y 10 puntos, respectivamente (29 puntos en total).

También se puede ejecutar la interfaz directamente con:

```bash
python3 -m src.comp.menu
```

## 8. Pruebas y validación

El proyecto contiene dos módulos de pruebas:

- `tests/test_algoritmos_geometricos.py`: pruebas unitarias de detección geométrica, clasificación y cálculo de áreas.
- `tests/test_integracion.py`: pruebas del flujo de datos, conversión a `FiguraItem`, conteos, ordenamiento con Merge Sort y componentes de la interfaz.

Para ejecutar todas las pruebas desde la raíz del proyecto:

```bash
python3 -m unittest discover -s tests -v
```

Las pruebas de las pantallas Tkinter necesitan un entorno gráfico. Cuando no hay una pantalla disponible, esas pruebas se omiten mediante `skip`; las demás pruebas continúan ejecutándose.

Los casos cubren, entre otros aspectos:

- Listas vacías y entradas con pocos puntos.
- Puntos repetidos.
- Cuadrados y rectángulos rotados.
- Triángulos acutángulos y rectángulos.
- Clasificación excluyente de cuadrados.
- Cálculo de áreas y conservación de datos.
- Áreas iguales y estabilidad del ordenamiento.
- Conteos por tipo y presentación del resumen.
- Representación de puntos, figuras y leyendas en el plano cartesiano.

## 9. Resultado de las listas de demostración

Con las listas incluidas actualmente en `main.py`, las pruebas de integración verifican un total de **79 figuras detectadas**:

| Tipo de figura | Cantidad |
|---|---:|
| Rectángulos | 3 |
| Cuadrados | 2 |
| Triángulos acutángulos | 27 |
| Triángulos rectángulos | 47 |
| **Total** | **79** |

El total corresponde a todas las combinaciones que cumplen las condiciones geométricas de los algoritmos. Por tanto, una misma lista puede producir varias figuras; no se limita a detectar una sola figura por lista.

## 10. Documentación académica y sustentación

Para la entrega académica y la sustentación se debe documentar cada algoritmo con:

- Descripción del problema que resuelve.
- Entradas y salidas.
- Precondiciones y poscondiciones.
- Pseudocódigo.
- Prueba de escritorio que muestre su funcionamiento.
- Análisis del costo computacional.
- Complejidad temporal y espacial.
- Explicación de las decisiones de diseño y de los resultados.

La sustentación es individual. Cada integrante debe poder explicar los algoritmos, justificar las fórmulas geométricas, realizar una prueba de escritorio y argumentar el costo computacional de la solución.

## 11. Evaluación del proyecto

| Componente | Porcentaje |
|---|---:|
| Sustentación individual | 70 % |
| Funcionamiento del código y sus funcionalidades | 30 % |
| **Total** | **100 %** |

## 12. Estado del desarrollo

| Fase | Descripción | Estado |
|---|---|---|
| 1 | Datos de entrada, estructura del proyecto y clase `Figura` | Completada |
| 2 | Operaciones geométricas auxiliares y cálculo de áreas | Completada |
| 3 | Identificación y clasificación de figuras | Completada |
| 4 | Conteo y agrupación por tipo | Completada |
| 5 | Ordenamiento ascendente mediante Merge Sort | Completada |
| 6 | Interfaz gráfica, menú y plano cartesiano | Implementada; validada mediante pruebas automatizadas |
| 7 | Pruebas unitarias y de integración | Implementadas |
| 8 | Informe académico, pseudocódigo y preparación de sustentación | Pendiente de completar |

---

**Repositorio:** https://github.com/andfelg/ada-proy
