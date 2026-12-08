# Proyecto ADA – Análisis y Diseño de Algoritmos

## 1. Descripción

Proyecto académico desarrollado para la asignatura Análisis y Diseño de Algoritmos. Su propósito es construir un programa que dé solución a los requerimientos planteados por el docente de geometría de grado séptimo, mediante algoritmos que permitan identificar figuras geométricas formadas por conjuntos de puntos en el plano cartesiano, calcular sus áreas, contabilizarlas, ordenarlas y representarlas gráficamente.

## 2. Objetivos

- Procesar diferentes listas de puntos.
- Identificar rectángulos, cuadrados, triángulos acutángulos y triángulos rectángulos.
- Contabilizar las figuras encontradas por tipo.
- Calcular el área de cada figura.
- Ordenar las figuras de menor a mayor área.
- Representar los puntos y las figuras en el plano cartesiano.

## 3. Tecnologías y herramientas

- Python: lenguaje de programación.
- Matplotlib: representación gráfica.
- Git y GitHub: control de versiones y colaboración.

Matplotlib se utilizará exclusivamente para visualizar. La identificación geométrica, los cálculos y el ordenamiento serán implementados mediante algoritmos propios.

## 4. Decisiones de diseño

| Aspecto | Decisión |
|---|---|
| Identificación de figuras | Evaluar todas las combinaciones posibles de puntos. |
| Clasificación de cuadrados | Exclusiva: no se contabilizan nuevamente como rectángulos. |
| Ordenamiento | Merge Sort. |
| Criterio de ordenamiento | Área de menor a mayor. |
| Visualización | Matplotlib. |
| Representación de puntos | Pares de coordenadas (x, y). |

## 5. Reglas de entrada

- Se trabajará con varias listas de puntos.
- Cada lista tendrá al menos cuatro puntos distintos.
- Cada punto se representará mediante dos coordenadas.
- Se admitirán coordenadas positivas, negativas y cero.
- Se validarán los puntos repetidos.

## 6. Organización algorítmica

La solución se dividirá en varios algoritmos independientes. Cada uno tendrá una responsabilidad específica y sus resultados serán utilizados por el programa principal.

Entre los algoritmos previstos se encuentran:

1. Generación de combinaciones de puntos.
2. Identificación de rectángulos.
3. Identificación de cuadrados.
4. Identificación y clasificación de triángulos.
5. Cálculo de áreas.
6. Conteo de figuras por tipo.
7. Ordenamiento de figuras mediante Merge Sort.
8. Visualización de puntos y figuras.

El programa principal coordinará estos algoritmos y presentará los resultados.

## 7. Documentación académica obligatoria

De acuerdo con las indicaciones del docente, para cada algoritmo desarrollado se preparará:

- Descripción del problema que resuelve.
- Pseudocódigo.
- Entradas y salidas.
- Prueba de escritorio que muestre su funcionamiento.
- Análisis del costo computacional.
- Complejidad temporal y espacial.
- Explicación de su funcionamiento.

Además, cada función o procedimiento creado o modificado tendrá documentación técnica en el código.

## 8. Pruebas y validación

Se prepararán pruebas para verificar:

- Listas con cuatro o más puntos.
- Coordenadas positivas, negativas y cero.
- Puntos repetidos y puntos alineados.
- Identificación correcta de cada figura.
- Clasificación excluyente de cuadrados.
- Cálculo de áreas.
- Conteo por tipo.
- Ordenamiento ascendente mediante Merge Sort.
- Representación gráfica.

Las pruebas de escritorio permitirán verificar el comportamiento de los algoritmos antes y durante su implementación.

## 9. Informe del proyecto

Se elaborará un informe académico que reúna los elementos solicitados por el docente:

- Descripción general de la solución.
- Diseño y explicación de cada algoritmo.
- Pseudocódigo de cada algoritmo.
- Pruebas de escritorio.
- Análisis de costos computacionales.
- Resultados y conclusiones.

## 10. Sustentación y evaluación

La evaluación del proyecto se distribuye de la siguiente manera:

| Componente | Porcentaje |
|---|---:|
| Sustentación individual | 70 % |
| Funcionamiento del código y sus funcionalidades | 30 % |
| Total | 100 % |

La sustentación tiene carácter individual. Por esta razón, cada integrante deberá comprender y poder explicar los algoritmos, las pruebas de escritorio, las decisiones de diseño y los costos computacionales.

## 11. Fases de desarrollo

| Fase | Descripción | Estado |
|---|---|---|
| 1 | Datos, estructura, clase Figura e importaciones | Pendiente |
| 2 | Operaciones geométricas auxiliares | Pendiente |
| 3 | Identificación de figuras | Pendiente |
| 4 | Conteo de figuras | Pendiente |
| 5 | Cálculo de áreas y Merge Sort | Pendiente |
| 6 | Visualización y menú | Pendiente |
| 7 | Pruebas, documentación e informe final | Pendiente |

Cada fase deberá producir tanto los elementos de software como la documentación académica correspondiente.

---

**Proyecto académico – Análisis y Diseño de Algoritmos.**
