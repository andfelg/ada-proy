"""
Interfaz gráfica de la aplicación de figuras geométricas.

La interfaz recibe objetos de la clase `Figura` y se encarga únicamente de
presentarlos: no calcula figuras ni áreas. Cada figura debe tener la estructura
definida en `src/classes/Figura.py`:

    tipo   -> nombre de la figura ("rectangulo", "cuadrado", etc.)
    puntos -> lista de aristas dirigidas o, de forma alternativa, de vértices
    area   -> área calculada por la lógica del proyecto

Para ejecutar la aplicación desde la raíz del proyecto:

    python -m src.comp.menu

También se puede integrar desde otro módulo:

    from src.comp.menu import ejecutar_app
    ejecutar_app(figuras=mis_figuras, listas_puntos=mis_listas)
"""

import math
import tkinter as tk
from tkinter import ttk

try:
    from classes.Figura import Figura
except ModuleNotFoundError:  # Permite importar el módulo desde la raíz del proyecto.
    from src.classes.Figura import Figura

try:
    from func.area import calcular_area, ordenar_por_area
except ModuleNotFoundError:  # Permite importar el módulo desde la raíz del proyecto.
    from src.func.area import calcular_area, ordenar_por_area


# ---------------------------------------------------------------------------
# Paleta y configuración visual
# ---------------------------------------------------------------------------

COLOR_FONDO = "#f4f6fb"
COLOR_PANEL = "#ffffff"
COLOR_SIDEBAR = "#132238"
COLOR_SIDEBAR_ACTIVO = "#1f3b5c"
COLOR_ACENTO = "#e07a2d"
COLOR_TEXTO = "#1c2430"
COLOR_TEXTO_SUAVE = "#5b6675"
COLOR_BORDE = "#dbe2ec"
COLOR_GRID = "#eef2f8"
COLOR_EJE = "#9aa5b1"

FUENTE = "Segoe UI"
FUENTE_TITULO = (FUENTE, 22, "bold")
FUENTE_SUBTITULO = (FUENTE, 11)
FUENTE_SECCION = (FUENTE, 13, "bold")
FUENTE_NORMAL = (FUENTE, 10)
FUENTE_PEQUENA = (FUENTE, 9)

TIPOS = (
    {
        "clave": "rectangulo",
        "singular": "Rectángulo",
        "plural": "Rectángulos",
        "descripcion": "Cuatro lados y cuatro ángulos rectos.",
        "color": "#2f80ed",
        "color_suave": "#eaf2fe",
    },
    {
        "clave": "cuadrado",
        "singular": "Cuadrado",
        "plural": "Cuadrados",
        "descripcion": "Cuatro lados iguales y ángulos rectos.",
        "color": "#27ae60",
        "color_suave": "#e8f8ef",
    },
    {
        "clave": "triangulo acutangulo",
        "singular": "Triángulo acutángulo",
        "plural": "Triángulos acutángulos",
        "descripcion": "Tres ángulos interiores agudos.",
        "color": "#9b51e0",
        "color_suave": "#f3eafd",
    },
    {
        "clave": "triangulo rectangulo",
        "singular": "Triángulo rectángulo",
        "plural": "Triángulos rectángulos",
        "descripcion": "Un ángulo interior recto.",
        "color": "#e07a2d",
        "color_suave": "#fdf1e8",
    },
)

TIPOS_POR_CLAVE = {tipo["clave"]: tipo for tipo in TIPOS}

# Con más figuras que este número, la leyenda del plano se resume por tipo.
LEYENDA_MAX_INDIVIDUAL = 5


# ---------------------------------------------------------------------------
# Utilidades de datos
# ---------------------------------------------------------------------------

def _numero_area(area):
    """Convierte un área a número para poder ordenar y sumar."""
    try:
        return float(area)
    except (TypeError, ValueError):
        return 0.0


def _formato_area(area):
    """Presenta un área con coma decimal y sin ceros innecesarios."""
    valor = _numero_area(area)
    if abs(valor - round(valor)) < 1e-9:
        return str(int(round(valor)))
    return f"{valor:.2f}".replace(".", ",")


def _formato_numero(valor):
    """Presenta coordenadas y valores de ejes de forma compacta."""
    if abs(valor - round(valor)) < 1e-9:
        return str(int(round(valor)))
    return f"{valor:.1f}".replace(".", ",")


def _es_punto(valor):
    """Indica si el valor tiene forma de coordenada (x, y)."""
    return (
        isinstance(valor, (tuple, list))
        and len(valor) == 2
        and isinstance(valor[0], (int, float))
        and isinstance(valor[1], (int, float))
    )


def _extraer_aristas(figura):
    """
    Obtiene las aristas de una Figura.

    Se acepta el formato principal del proyecto (lista de aristas dirigidas)
    y, por tolerancia, una lista de vértices. Así la interfaz puede recibir
    figuras producidas por cualquiera de las funciones del equipo.

    Retorna:
        Lista de aristas ``[(origen, destino), ...]`` con puntos como tuplas.
        Los elementos mal formados se descartan.

    Poscondiciones:
        Con el formato de aristas, la salida tiene las mismas aristas, en el
        mismo orden, que ``figura.puntos``.

    Complejidad temporal: O(k). Complejidad espacial: O(k), k = aristas.
    """
    datos = getattr(figura, "puntos", None) or []
    if not datos:
        return []

    if _es_punto(datos[0]):
        vertices = [tuple(punto) for punto in datos if _es_punto(punto)]
        if len(vertices) < 2:
            return []
        return [
            (vertices[i], vertices[(i + 1) % len(vertices)])
            for i in range(len(vertices))
        ]

    aristas = []
    for arista in datos:
        if (
            isinstance(arista, (tuple, list))
            and len(arista) == 2
            and _es_punto(arista[0])
            and _es_punto(arista[1])
        ):
            aristas.append((tuple(arista[0]), tuple(arista[1])))
    return aristas


def _extraer_vertices(aristas):
    """
    Recorre las aristas y devuelve los vértices sin repetir el cierre.

    Para [(p0, p1), (p1, p2), (p2, p3), (p3, p0)] retorna [p0, p1, p2, p3].

    Precondiciones:
        Las aristas son consecutivas: el destino de una es el origen de la
        siguiente (así las construyen los algoritmos).

    Complejidad temporal: O(k). Complejidad espacial: O(k), k = aristas.
    """
    vertices = []
    for origen, destino in aristas:
        if not vertices or vertices[-1] != origen:
            vertices.append(origen)
        if vertices[-1] != destino:
            vertices.append(destino)

    limpios = []
    for punto in vertices:
        if not limpios or limpios[-1] != punto:
            limpios.append(punto)

    if len(limpios) > 1 and limpios[0] == limpios[-1]:
        limpios.pop()
    return limpios


def _aristas_desde_vertices(vertices):
    """Convierte una secuencia de vértices en aristas dirigidas cerradas."""
    return [
        (vertices[i], vertices[(i + 1) % len(vertices)])
        for i in range(len(vertices))
    ]


def _crear_figura(tipo, vertices):
    """Construye una Figura de demostración con su área calculada."""
    aristas = _aristas_desde_vertices(vertices)
    area = calcular_area(tipo, aristas)
    return Figura(tipo, aristas, area)


def _listas_demostracion():
    """Cuatro listas de puntos para mostrar la funcionalidad de la interfaz."""
    return [
        {
            "nombre": "Lista 1 · Rectángulos",
            "puntos": [(0, 0), (4, 0), (4, 3), (0, 3), (8, 8)],
        },
        {
            "nombre": "Lista 2 · Cuadrados",
            "puntos": [
                (1, 1),
                (4, 1),
                (4, 4),
                (1, 4),
                (6, 5),
                (6, 2),
                (8, 2),
                (8, 4),
                (6, 4),
            ],
        },
        {
            "nombre": "Lista 3 · Triángulos",
            "puntos": [(0, 0), (4, 0), (2, 3), (6, 0), (10, 0), (7, 4)],
        },
        {
            "nombre": "Lista 4 · Mixta",
            "puntos": [
                (7, -1),
                (12, -1),
                (12, 1),
                (7, 1),
                (0, 5),
                (4, 5),
                (0, 8),
                (7, 5),
                (11, 5),
                (7, 8),
            ],
        },
    ]


def _figuras_demostracion():
    """
    Figuras de ejemplo con el formato de la clase Figura.

    La aplicación real debe recibir aquí las figuras producidas por la lógica
    de identificación y por el cálculo de áreas del proyecto.
    """
    return [
        _crear_figura("rectangulo", [(0, 0), (4, 0), (4, 3), (0, 3)]),
        _crear_figura("rectangulo", [(7, -1), (12, -1), (12, 1), (7, 1)]),
        _crear_figura("cuadrado", [(1, 1), (4, 1), (4, 4), (1, 4)]),
        _crear_figura("cuadrado", [(6, 2), (8, 2), (8, 4), (6, 4)]),
        _crear_figura("triangulo acutangulo", [(0, 0), (4, 0), (2, 3)]),
        _crear_figura("triangulo acutangulo", [(6, 0), (10, 0), (7, 4)]),
        _crear_figura("triangulo rectangulo", [(0, 5), (4, 5), (0, 8)]),
        _crear_figura("triangulo rectangulo", [(7, 5), (11, 5), (7, 8)]),
    ]


def _normalizar_listas(listas):
    """
    Admite listas de puntos o diccionarios con nombre y puntos.

    Retorna:
        Lista de diccionarios ``{"nombre": str, "puntos": [(x, y), ...]}``,
        uno por lista de entrada y en el mismo orden. Se descartan los
        valores que no tienen forma de punto; los puntos repetidos se
        conservan, porque son parte de la entrada.

    Complejidad temporal: O(P). Complejidad espacial: O(P), P = total de
    puntos.
    """
    if isinstance(listas, dict):
        entradas = [
            {"nombre": nombre, "puntos": puntos}
            for nombre, puntos in listas.items()
        ]
    else:
        entradas = list(listas or [])
        # También se admite una sola lista de puntos: [(x, y), ...].
        if entradas and _es_punto(entradas[0]):
            entradas = [entradas]

    resultado = []
    for indice, entrada in enumerate(entradas):
        if isinstance(entrada, dict):
            nombre = entrada.get("nombre") or f"Lista {indice + 1}"
            puntos = entrada.get("puntos") or entrada.get("points") or []
        else:
            nombre = f"Lista {indice + 1}"
            puntos = entrada

        puntos_limpios = [tuple(punto) for punto in puntos if _es_punto(punto)]
        resultado.append({"nombre": str(nombre), "puntos": puntos_limpios})

    return resultado


class FiguraItem:
    """
    Figura preparada para ser mostrada por la interfaz.

    Envuelve un objeto Figura sin modificarlo y agrega los datos que
    necesitan las pantallas.

    Atributos:
        figura: el objeto Figura original.
        clave: tipo usado para agrupar (una clave de TIPOS o "otra").
        nombre: nombre visible, por ejemplo "Cuadrado 2".
        tipo_original: ``figura.tipo`` tal como lo entregó el algoritmo.
        area: ``figura.area``, sin recalcular.
        aristas: aristas de ``figura.puntos`` (ver ``_extraer_aristas``).
        vertices: vértices obtenidos de las aristas, sin repetir el cierre.

    Complejidad temporal y espacial de la construcción: O(k), k = aristas.
    """

    def __init__(self, figura, clave, nombre):
        self.figura = figura
        self.clave = clave
        self.nombre = nombre
        self.tipo_original = getattr(figura, "tipo", clave)
        self.area = getattr(figura, "area", 0)
        self.aristas = _extraer_aristas(figura)
        self.vertices = _extraer_vertices(self.aristas)


def _preparar_items(figuras):
    """
    Convierte objetos Figura en elementos con nombre e información útil.

    Parámetros:
        figuras: lista de objetos Figura.

    Retorna:
        Lista de FiguraItem en el mismo orden que la entrada.

    Precondiciones:
        Para que la numeración vaya de menor a mayor área, la entrada debe
        estar ordenada por área (``_preparar_datos`` la ordena antes con
        Merge Sort).

    Poscondiciones:
        - Hay un FiguraItem por cada Figura: no se pierde ninguna.
        - Dentro de cada tipo los nombres se numeran 1, 2, 3... según el
          orden de la entrada.

    Complejidad temporal: O(f) (cada figura tiene a lo sumo 4 aristas).
    Complejidad espacial: O(f), f = cantidad de figuras.
    """
    items = []
    contadores = {tipo["clave"]: 0 for tipo in TIPOS}

    for figura in figuras:
        clave = getattr(figura, "tipo", "")
        if clave not in TIPOS_POR_CLAVE:
            clave = "otra"

        contadores[clave] = contadores.get(clave, 0) + 1
        nombre_predefinido = getattr(figura, "nombre", None)
        if nombre_predefinido:
            nombre = str(nombre_predefinido)
        elif clave == "otra":
            nombre = f"Figura {contadores[clave]}"
        else:
            nombre = f"{TIPOS_POR_CLAVE[clave]['singular']} {contadores[clave]}"

        items.append(FiguraItem(figura, clave, nombre))

    return items


def _preparar_datos(figuras):
    """
    Ordena las figuras con Merge Sort, las convierte y las agrupa por tipo.

    Es la parte de la ventana principal que no depende de Tkinter, por lo que
    puede probarse sin pantalla.

    Parámetros:
        figuras: iterable de objetos Figura (con ``tipo``, ``puntos`` y
            ``area``), en cualquier orden.

    Retorna:
        Tupla ``(items, por_tipo)``:
            items: lista de FiguraItem ordenada de menor a mayor área.
            por_tipo: diccionario {clave de TIPOS: lista de FiguraItem}.

    Precondiciones:
        Cada figura tiene un área numérica (o convertible a número).

    Poscondiciones:
        - ``len(items) == len(figuras)``: no se pierde ninguna figura.
        - ``items`` está en orden ascendente por área. El orden lo produce
          ``ordenar_por_area`` (Merge Sort), que es estable: a igual área se
          conserva el orden de llegada.
        - La numeración ("Cuadrado 1", "Cuadrado 2", ...) sigue ese orden.
        - Cada lista de ``por_tipo`` está ordenada por área porque se llena
          recorriendo ``items`` en orden; no se vuelve a ordenar.
        - Las figuras de tipo desconocido quedan en ``items`` pero no en
          ``por_tipo``.

    Complejidad temporal:
        O(f log f) por Merge Sort, más O(f) por la conversión y la
        agrupación, donde f es la cantidad de figuras.

    Complejidad espacial:
        O(f).
    """
    items = _preparar_items(ordenar_por_area(list(figuras)))

    por_tipo = {tipo["clave"]: [] for tipo in TIPOS}
    for item in items:
        if item.clave in por_tipo:
            por_tipo[item.clave].append(item)

    return items, por_tipo


def _color_item(item):
    """Color asociado al tipo de una figura."""
    if item.clave in TIPOS_POR_CLAVE:
        return TIPOS_POR_CLAVE[item.clave]["color"]
    return "#7a8699"


# ---------------------------------------------------------------------------
# Plano cartesiano
# ---------------------------------------------------------------------------

def _paso_armonico(rango, objetivo=8):
    """Calcula un paso de cuadrícula cómodo para el rango visible."""
    if rango <= 0:
        return 1.0

    crudo = rango / max(objetivo, 1)
    exponente = math.floor(math.log10(crudo))
    magnitud = 10 ** exponente
    normalizado = crudo / magnitud

    if normalizado <= 1:
        paso = 1
    elif normalizado <= 2:
        paso = 2
    elif normalizado <= 5:
        paso = 5
    else:
        paso = 10

    return paso * magnitud


class PlanoCartesiano(tk.Canvas):
    """Canvas que dibuja puntos, ejes, cuadrícula y figuras geométricas."""

    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            bg=COLOR_PANEL,
            highlightthickness=1,
            highlightbackground=COLOR_BORDE,
            **kwargs,
        )
        self._puntos = []
        self._figuras = []
        self._etiquetar_puntos = True
        self._rellenar = False
        self._mensaje = "Sin datos para graficar"
        self._tamano = (0, 0)
        self.bind("<Configure>", self._al_cambiar_tamano)

    def _al_cambiar_tamano(self, evento):
        tamano = (evento.width, evento.height)
        if tamano != self._tamano:
            self._tamano = tamano
            self._redibujar()

    def limpiar(self, mensaje="No hay datos para graficar"):
        self._puntos = []
        self._figuras = []
        self._mensaje = mensaje
        self._redibujar()

    def mostrar_puntos(self, puntos):
        self._puntos = [tuple(punto) for punto in puntos if _es_punto(punto)]
        self._figuras = []
        self._etiquetar_puntos = True
        self._rellenar = False
        self._mensaje = "No hay puntos para graficar"
        self._redibujar()

    def mostrar_figuras(self, items, rellenar=None):
        self._puntos = []
        self._figuras = []

        for item in items:
            if not item.aristas:
                continue
            self._figuras.append(
                {
                    "aristas": item.aristas,
                    "vertices": item.vertices,
                    "color": _color_item(item),
                    "nombre": item.nombre,
                    "area": item.area,
                    "clave": item.clave,
                }
            )
            self._puntos.extend(item.vertices)

        self._etiquetar_puntos = True
        if rellenar is None:
            rellenar = len(self._figuras) == 1
        self._rellenar = rellenar
        self._mensaje = "No hay figuras para graficar"
        self._redibujar()

    def _redibujar(self):
        self.delete("all")

        ancho = max(self.winfo_width(), 1)
        alto = max(self.winfo_height(), 1)
        if ancho <= 30 or alto <= 30:
            return

        if not self._puntos and not self._figuras:
            self.create_text(
                ancho / 2,
                alto / 2,
                text=self._mensaje,
                fill=COLOR_TEXTO_SUAVE,
                font=(FUENTE, 12),
                justify="center",
            )
            return

        puntos = list(self._puntos)
        for figura in self._figuras:
            for arista in figura["aristas"]:
                puntos.extend(arista)

        xs = [punto[0] for punto in puntos]
        ys = [punto[1] for punto in puntos]

        xmin = min(0.0, min(xs))
        xmax = max(0.0, max(xs))
        ymin = min(0.0, min(ys))
        ymax = max(0.0, max(ys))

        if xmax == xmin:
            xmin -= 1
            xmax += 1
        if ymax == ymin:
            ymin -= 1
            ymax += 1

        rango_x = xmax - xmin
        rango_y = ymax - ymin
        margen = 56

        # La leyenda ocupa una franja superior reservada para que no tape
        # ninguna parte del dibujo.
        leyenda = self._entradas_leyenda()
        alto_leyenda = 18 * len(leyenda) + 16 if leyenda else 0
        margen_superior = max(margen, 12 + alto_leyenda + 28) if leyenda else margen
        alto_util = alto - margen - margen_superior

        escala = min(
            (ancho - 2 * margen) / rango_x,
            alto_util / rango_y if alto_util > 0 else 0,
        )
        if escala <= 0:
            escala = 1

        ancho_dibujo = rango_x * escala
        alto_dibujo = rango_y * escala
        desplazamiento_x = (ancho - ancho_dibujo) / 2
        desplazamiento_y = margen_superior + (alto_util - alto_dibujo) / 2

        def a_pantalla(punto):
            return (
                desplazamiento_x + (punto[0] - xmin) * escala,
                desplazamiento_y + (ymax - punto[1]) * escala,
            )

        paso = _paso_armonico(max(rango_x, rango_y))
        x_cero, y_cero = a_pantalla((0, 0))

        # Cuadrícula
        inicio_x = math.floor(xmin / paso) * paso
        fin_x = math.ceil(xmax / paso) * paso
        valor = inicio_x
        while valor <= fin_x + paso * 0.5:
            px, _ = a_pantalla((valor, 0))
            if abs(valor) > 1e-9:
                self.create_line(
                    px,
                    0,
                    px,
                    alto,
                    fill=COLOR_GRID,
                    dash=(2, 4),
                )
            valor += paso

        inicio_y = math.floor(ymin / paso) * paso
        fin_y = math.ceil(ymax / paso) * paso
        valor = inicio_y
        while valor <= fin_y + paso * 0.5:
            _, py = a_pantalla((0, valor))
            if abs(valor) > 1e-9:
                self.create_line(
                    0,
                    py,
                    ancho,
                    py,
                    fill=COLOR_GRID,
                    dash=(2, 4),
                )
            valor += paso

        # Ejes
        self.create_line(0, y_cero, ancho, y_cero, fill=COLOR_EJE, width=1.5)
        self.create_line(x_cero, 0, x_cero, alto, fill=COLOR_EJE, width=1.5)

        # Marcas de los ejes
        valor = inicio_x
        while valor <= fin_x + paso * 0.5:
            if abs(valor) > 1e-9:
                px, _ = a_pantalla((valor, 0))
                self.create_line(px, y_cero - 3, px, y_cero + 3, fill=COLOR_EJE)
                self.create_text(
                    px,
                    y_cero + 10,
                    text=_formato_numero(valor),
                    anchor="n",
                    fill=COLOR_TEXTO_SUAVE,
                    font=FUENTE_PEQUENA,
                )
            valor += paso

        valor = inicio_y
        while valor <= fin_y + paso * 0.5:
            if abs(valor) > 1e-9:
                _, py = a_pantalla((0, valor))
                self.create_line(x_cero - 3, py, x_cero + 3, py, fill=COLOR_EJE)
                self.create_text(
                    x_cero - 8,
                    py,
                    text=_formato_numero(valor),
                    anchor="e",
                    fill=COLOR_TEXTO_SUAVE,
                    font=FUENTE_PEQUENA,
                )
            valor += paso

        # Figuras
        for figura in self._figuras:
            vertices = figura["vertices"]
            if len(vertices) >= 3 and self._rellenar:
                coordenadas = []
                for punto in vertices:
                    coordenadas.extend(a_pantalla(punto))
                self.create_polygon(
                    coordenadas,
                    fill=figura["color"],
                    stipple="gray25",
                    outline="",
                )

            for origen, destino in figura["aristas"]:
                self.create_line(
                    *a_pantalla(origen),
                    *a_pantalla(destino),
                    fill=figura["color"],
                    width=2.5,
                )

            for punto in vertices:
                px, py = a_pantalla(punto)
                self.create_oval(
                    px - 3.5,
                    py - 3.5,
                    px + 3.5,
                    py + 3.5,
                    fill=figura["color"],
                    outline=COLOR_PANEL,
                    width=1,
                )

        # Puntos sueltos (pantalla de puntos): se marcan con un círculo propio,
        # ya que no pertenecen a ninguna figura.
        if not self._figuras:
            for punto in self._puntos:
                px, py = a_pantalla(punto)
                self.create_oval(
                    px - 4.5,
                    py - 4.5,
                    px + 4.5,
                    py + 4.5,
                    fill=COLOR_ACENTO,
                    outline=COLOR_PANEL,
                    width=1.5,
                )

        # Etiquetas de puntos
        puntos_unicos = []
        for punto in puntos:
            if punto not in puntos_unicos:
                puntos_unicos.append(punto)

        if self._etiquetar_puntos and len(puntos_unicos) <= 16:
            for punto in puntos_unicos:
                px, py = a_pantalla(punto)
                etiqueta = (
                    f"({_formato_numero(punto[0])}, "
                    f"{_formato_numero(punto[1])})"
                )
                self.create_text(
                    px + 7,
                    py - 7,
                    text=etiqueta,
                    anchor="sw",
                    fill=COLOR_TEXTO_SUAVE,
                    font=(FUENTE, 8),
                )

        # Leyenda
        if leyenda:
            ancho_leyenda = 260
            self.create_rectangle(
                12,
                12,
                12 + ancho_leyenda,
                12 + alto_leyenda,
                fill=COLOR_PANEL,
                outline=COLOR_BORDE,
            )
            y = 20
            for color, texto in leyenda:
                self.create_line(
                    24,
                    y + 7,
                    44,
                    y + 7,
                    fill=color,
                    width=3,
                )
                self.create_text(
                    52,
                    y,
                    text=texto,
                    anchor="nw",
                    fill=COLOR_TEXTO,
                    font=FUENTE_PEQUENA,
                )
                y += 18

    def _entradas_leyenda(self):
        """
        Líneas de la leyenda como pares (color, texto).

        Con pocas figuras se lista cada una con su área. Con más de
        ``LEYENDA_MAX_INDIVIDUAL`` se resume por tipo (cantidad de figuras),
        para que la leyenda tenga como máximo una línea por tipo.
        """
        if not self._figuras:
            return []

        if len(self._figuras) <= LEYENDA_MAX_INDIVIDUAL:
            return [
                (
                    figura["color"],
                    f"{figura['nombre']} · área {_formato_area(figura['area'])}",
                )
                for figura in self._figuras
            ]

        conteo = {}
        for figura in self._figuras:
            clave = figura.get("clave")
            conteo[clave] = conteo.get(clave, 0) + 1

        entradas = []
        for tipo in TIPOS:
            cantidad = conteo.pop(tipo["clave"], 0)
            if cantidad:
                entradas.append(
                    (tipo["color"], f"{tipo['plural']} · {cantidad} figura(s)")
                )
        otras = sum(conteo.values())
        if otras:
            entradas.append(("#7a8699", f"Otras · {otras} figura(s)"))
        return entradas


# ---------------------------------------------------------------------------
# Componentes generales
# ---------------------------------------------------------------------------

def _boton(parent, texto, comando, color_fondo=COLOR_ACENTO, color_texto="#ffffff"):
    """Crea un botón plano con el estilo visual de la aplicación."""
    return tk.Button(
        parent,
        text=texto,
        command=comando,
        bg=color_fondo,
        fg=color_texto,
        activebackground=color_fondo,
        activeforeground=color_texto,
        relief="flat",
        bd=0,
        padx=14,
        pady=8,
        cursor="hand2",
        font=(FUENTE, 9, "bold"),
    )


def _encabezado(parent, titulo, subtitulo):
    """Crea el encabezado común de las pantallas."""
    marco = tk.Frame(parent, bg=COLOR_FONDO)
    tk.Label(
        marco,
        text=titulo,
        bg=COLOR_FONDO,
        fg=COLOR_TEXTO,
        font=FUENTE_TITULO,
        anchor="w",
    ).pack(anchor="w")
    tk.Label(
        marco,
        text=subtitulo,
        bg=COLOR_FONDO,
        fg=COLOR_TEXTO_SUAVE,
        font=FUENTE_SUBTITULO,
        anchor="w",
        justify="left",
    ).pack(anchor="w", pady=(4, 0))
    return marco


def _panel(parent):
    """Crea un panel blanco con borde suave."""
    return tk.Frame(
        parent,
        bg=COLOR_PANEL,
        highlightthickness=1,
        highlightbackground=COLOR_BORDE,
    )


def _crear_tarjeta(parent, tipo):
    """Crea una tarjeta de conteo para un tipo de figura."""
    marco = _panel(parent)
    franja = tk.Frame(marco, bg=tipo["color"], height=5)
    franja.pack(fill="x")

    contenido = tk.Frame(marco, bg=COLOR_PANEL)
    contenido.pack(fill="both", expand=True, padx=16, pady=12)

    valor = tk.Label(
        contenido,
        text="0",
        bg=COLOR_PANEL,
        fg=tipo["color"],
        font=(FUENTE, 26, "bold"),
        anchor="w",
    )
    valor.pack(anchor="w")

    tk.Label(
        contenido,
        text=tipo["plural"],
        bg=COLOR_PANEL,
        fg=COLOR_TEXTO,
        font=(FUENTE, 10, "bold"),
        anchor="w",
    ).pack(anchor="w")

    tk.Label(
        contenido,
        text=tipo["descripcion"],
        bg=COLOR_PANEL,
        fg=COLOR_TEXTO_SUAVE,
        font=FUENTE_PEQUENA,
        anchor="w",
        justify="left",
        wraplength=210,
    ).pack(anchor="w", pady=(3, 0))

    return marco, valor


# ---------------------------------------------------------------------------
# Pantallas
# ---------------------------------------------------------------------------

class PantallaInicio(tk.Frame):
    """Pantalla de bienvenida con conteos y listas de puntos."""

    def __init__(self, master, app):
        super().__init__(master, bg=COLOR_FONDO)
        self.app = app

        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)

        cabecera = _encabezado(
            self,
            "Analizador de figuras geométricas",
            "Proyecto de Análisis y Diseño de Algoritmos · Plano cartesiano y figuras",
        )
        cabecera.grid(row=0, column=0, sticky="ew", padx=28, pady=(24, 16))

        tarjetas = tk.Frame(self, bg=COLOR_FONDO)
        tarjetas.grid(row=1, column=0, sticky="ew", padx=28)
        for columna in range(len(TIPOS)):
            tarjetas.columnconfigure(columna, weight=1, uniform="tarjetas")

        self.valores = {}
        for indice, tipo in enumerate(TIPOS):
            tarjeta, valor = _crear_tarjeta(tarjetas, tipo)
            tarjeta.grid(
                row=0,
                column=indice,
                sticky="nsew",
                padx=(0 if indice == 0 else 8, 0),
            )
            self.valores[tipo["clave"]] = valor

        totales = tk.Frame(self, bg=COLOR_FONDO)
        totales.grid(row=2, column=0, sticky="ew", padx=28, pady=(16, 12))
        self.total_figuras = tk.Label(
            totales,
            text="",
            bg=COLOR_FONDO,
            fg=COLOR_TEXTO,
            font=(FUENTE, 11, "bold"),
        )
        self.total_figuras.pack(side="left")
        self.total_puntos = tk.Label(
            totales,
            text="",
            bg=COLOR_FONDO,
            fg=COLOR_TEXTO_SUAVE,
            font=FUENTE_NORMAL,
        )
        self.total_puntos.pack(side="left", padx=(18, 0))

        cuerpo = tk.Frame(self, bg=COLOR_FONDO)
        cuerpo.grid(row=3, column=0, sticky="nsew", padx=28, pady=(0, 24))
        cuerpo.columnconfigure(0, weight=1)
        cuerpo.columnconfigure(1, weight=1)
        cuerpo.rowconfigure(0, weight=1)

        panel_listas = _panel(cuerpo)
        panel_listas.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        titulo_listas = tk.Frame(panel_listas, bg=COLOR_PANEL)
        titulo_listas.pack(fill="x", padx=18, pady=(16, 8))
        tk.Label(
            titulo_listas,
            text="Listas de puntos",
            bg=COLOR_PANEL,
            fg=COLOR_TEXTO,
            font=FUENTE_SECCION,
        ).pack(side="left")
        _boton(
            titulo_listas,
            "Ver planos",
            lambda: self.app.mostrar("puntos"),
            color_fondo=COLOR_ACENTO,
        ).pack(side="right")

        self.lista_paneles = tk.Frame(panel_listas, bg=COLOR_PANEL)
        self.lista_paneles.pack(fill="both", expand=True, padx=18, pady=(0, 18))

        panel_info = _panel(cuerpo)
        panel_info.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        tk.Label(
            panel_info,
            text="¿Qué puedes hacer?",
            bg=COLOR_PANEL,
            fg=COLOR_TEXTO,
            font=FUENTE_SECCION,
            anchor="w",
        ).pack(fill="x", padx=18, pady=(16, 10))

        acciones = (
            ("Puntos", "Visualiza cada lista de puntos en el plano cartesiano."),
            ("Figuras", "Recorre una pantalla independiente para rectángulos, "
                        "cuadrados y cada tipo de triángulo."),
            ("Áreas", "Consulta el área y los vértices de cada figura."),
            ("Resumen", "Contabiliza las figuras y ordénalas de menor a mayor área."),
        )
        for titulo, descripcion in acciones:
            fila = tk.Frame(panel_info, bg=COLOR_PANEL)
            fila.pack(fill="x", padx=18, pady=(0, 10))
            tk.Label(
                fila,
                text="•",
                bg=COLOR_PANEL,
                fg=COLOR_ACENTO,
                font=(FUENTE, 14, "bold"),
            ).pack(side="left", anchor="n")
            texto = tk.Frame(fila, bg=COLOR_PANEL)
            texto.pack(side="left", fill="x", expand=True, padx=(6, 0))
            tk.Label(
                texto,
                text=titulo,
                bg=COLOR_PANEL,
                fg=COLOR_TEXTO,
                font=(FUENTE, 10, "bold"),
                anchor="w",
            ).pack(anchor="w")
            tk.Label(
                texto,
                text=descripcion,
                bg=COLOR_PANEL,
                fg=COLOR_TEXTO_SUAVE,
                font=FUENTE_NORMAL,
                anchor="w",
                justify="left",
                wraplength=360,
            ).pack(anchor="w")

        nota = tk.Label(
            panel_info,
            text="La interfaz recibe objetos Figura con tipo, puntos y área. "
                 "La identificación y los cálculos pertenecen a la lógica del proyecto.",
            bg=COLOR_PANEL,
            fg=COLOR_TEXTO_SUAVE,
            font=FUENTE_PEQUENA,
            justify="left",
            wraplength=430,
        )
        nota.pack(fill="x", padx=18, pady=(6, 18))

    def al_mostrar(self):
        for tipo in TIPOS:
            self.valores[tipo["clave"]].config(
                text=str(len(self.app.por_tipo.get(tipo["clave"], [])))
            )

        self.total_figuras.config(text=f"{len(self.app.items)} figuras encontradas")
        total_puntos = sum(len(lista["puntos"]) for lista in self.app.listas_puntos)
        self.total_puntos.config(
            text=f"{len(self.app.listas_puntos)} listas · {total_puntos} puntos"
        )

        for hijo in self.lista_paneles.winfo_children():
            hijo.destroy()

        if not self.app.listas_puntos:
            tk.Label(
                self.lista_paneles,
                text="No hay listas de puntos cargadas.",
                bg=COLOR_PANEL,
                fg=COLOR_TEXTO_SUAVE,
                font=FUENTE_NORMAL,
            ).pack(anchor="w")
            return

        for indice, lista in enumerate(self.app.listas_puntos):
            fila = tk.Frame(
                self.lista_paneles,
                bg=COLOR_FONDO,
                highlightthickness=1,
                highlightbackground=COLOR_BORDE,
            )
            fila.pack(fill="x", pady=(0, 8))
            tk.Label(
                fila,
                text=lista["nombre"],
                bg=COLOR_FONDO,
                fg=COLOR_TEXTO,
                font=(FUENTE, 10, "bold"),
                anchor="w",
            ).pack(side="left", padx=12, pady=9)
            tk.Label(
                fila,
                text=f"{len(lista['puntos'])} puntos",
                bg=COLOR_FONDO,
                fg=COLOR_TEXTO_SUAVE,
                font=FUENTE_PEQUENA,
            ).pack(side="right", padx=12)


class PantallaPuntos(tk.Frame):
    """Pantalla para visualizar los puntos de cada lista."""

    def __init__(self, master, app):
        super().__init__(master, bg=COLOR_FONDO)
        self.app = app
        self.indice_seleccionado = 0

        self.columnconfigure(0, weight=0, minsize=320)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)

        cabecera = _encabezado(
            self,
            "Puntos en el plano cartesiano",
            "Selecciona una lista para proyectar todos sus puntos.",
        )
        cabecera.grid(row=0, column=0, columnspan=2, sticky="ew", padx=28, pady=(24, 16))

        panel = _panel(self)
        panel.grid(row=1, column=0, sticky="nsew", padx=(28, 10), pady=(0, 24))
        panel.rowconfigure(1, weight=1)

        tk.Label(
            panel,
            text="Listas disponibles",
            bg=COLOR_PANEL,
            fg=COLOR_TEXTO,
            font=FUENTE_SECCION,
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=18, pady=(16, 10))

        contenedor_arbol = tk.Frame(panel, bg=COLOR_PANEL)
        contenedor_arbol.grid(row=1, column=0, sticky="nsew", padx=18)
        contenedor_arbol.columnconfigure(0, weight=1)
        contenedor_arbol.rowconfigure(0, weight=1)

        self.arbol = ttk.Treeview(
            contenedor_arbol,
            columns=("nombre", "cantidad"),
            show="headings",
            selectmode="browse",
            height=9,
        )
        self.arbol.heading("nombre", text="Lista")
        self.arbol.heading("cantidad", text="Puntos")
        self.arbol.column("nombre", width=210, anchor="w")
        self.arbol.column("cantidad", width=70, anchor="center")
        self.arbol.grid(row=0, column=0, sticky="nsew")
        self.arbol.bind("<<TreeviewSelect>>", self._al_seleccionar)

        barra = ttk.Scrollbar(
            contenedor_arbol,
            orient="vertical",
            command=self.arbol.yview,
        )
        barra.grid(row=0, column=1, sticky="ns")
        self.arbol.configure(yscrollcommand=barra.set)

        self.detalle = tk.Label(
            panel,
            text="",
            bg=COLOR_PANEL,
            fg=COLOR_TEXTO_SUAVE,
            font=FUENTE_NORMAL,
            justify="left",
            anchor="nw",
            wraplength=270,
        )
        self.detalle.grid(row=2, column=0, sticky="ew", padx=18, pady=(12, 18))

        self.plano = PlanoCartesiano(self)
        self.plano.grid(row=1, column=1, sticky="nsew", padx=(10, 28), pady=(0, 24))

    def al_mostrar(self):
        self.arbol.delete(*self.arbol.get_children())

        for indice, lista in enumerate(self.app.listas_puntos):
            self.arbol.insert(
                "",
                "end",
                iid=str(indice),
                values=(lista["nombre"], len(lista["puntos"])),
            )

        if not self.app.listas_puntos:
            self.indice_seleccionado = 0
            self.detalle.config(text="No hay listas de puntos cargadas.")
            self.plano.limpiar("No hay listas de puntos cargadas.")
            return

        if self.indice_seleccionado >= len(self.app.listas_puntos):
            self.indice_seleccionado = 0

        iid = str(self.indice_seleccionado)
        self.arbol.selection_set(iid)
        self.arbol.focus(iid)
        self._mostrar_lista(self.indice_seleccionado)

    def _al_seleccionar(self, _evento=None):
        seleccion = self.arbol.selection()
        if not seleccion:
            return
        self.indice_seleccionado = int(seleccion[0])
        self._mostrar_lista(self.indice_seleccionado)

    def _mostrar_lista(self, indice):
        lista = self.app.listas_puntos[indice]
        puntos = lista["puntos"]

        self.plano.mostrar_puntos(puntos)

        if puntos:
            texto_puntos = ", ".join(
                f"({_formato_numero(x)}, {_formato_numero(y)})"
                for x, y in puntos
            )
        else:
            texto_puntos = "La lista no contiene puntos válidos."

        self.detalle.config(
            text=(
                f"{len(puntos)} puntos\n\n"
                f"{texto_puntos}"
            )
        )


class PantallaFiguras(tk.Frame):
    """Pantalla independiente para un tipo de figura."""

    def __init__(self, master, app, clave_tipo):
        super().__init__(master, bg=COLOR_FONDO)
        self.app = app
        self.clave = clave_tipo
        self.info = TIPOS_POR_CLAVE[clave_tipo]
        self.items = []

        self.columnconfigure(0, weight=0, minsize=360)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)

        cabecera = tk.Frame(self, bg=COLOR_FONDO)
        cabecera.grid(row=0, column=0, columnspan=2, sticky="ew", padx=28, pady=(24, 16))
        cabecera.columnconfigure(0, weight=1)

        textos = tk.Frame(cabecera, bg=COLOR_FONDO)
        textos.grid(row=0, column=0, sticky="ew")
        tk.Label(
            textos,
            text=self.info["plural"],
            bg=COLOR_FONDO,
            fg=COLOR_TEXTO,
            font=FUENTE_TITULO,
            anchor="w",
        ).pack(anchor="w")
        self.subtitulo = tk.Label(
            textos,
            text=self.info["descripcion"],
            bg=COLOR_FONDO,
            fg=COLOR_TEXTO_SUAVE,
            font=FUENTE_SUBTITULO,
            anchor="w",
            justify="left",
        )
        self.subtitulo.pack(anchor="w", pady=(4, 0))

        self.contador = tk.Label(
            cabecera,
            text="0",
            bg=self.info["color_suave"],
            fg=self.info["color"],
            font=(FUENTE, 18, "bold"),
            padx=16,
            pady=6,
        )
        self.contador.grid(row=0, column=1, sticky="e")

        panel = _panel(self)
        panel.grid(row=1, column=0, sticky="nsew", padx=(28, 10), pady=(0, 24))
        panel.rowconfigure(1, weight=1)

        tk.Label(
            panel,
            text="Figuras encontradas",
            bg=COLOR_PANEL,
            fg=COLOR_TEXTO,
            font=FUENTE_SECCION,
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=18, pady=(16, 10))

        contenedor_arbol = tk.Frame(panel, bg=COLOR_PANEL)
        contenedor_arbol.grid(row=1, column=0, sticky="nsew", padx=18)
        contenedor_arbol.columnconfigure(0, weight=1)
        contenedor_arbol.rowconfigure(0, weight=1)

        self.arbol = ttk.Treeview(
            contenedor_arbol,
            columns=("nombre", "area"),
            show="headings",
            selectmode="extended",
            height=10,
        )
        self.arbol.heading("nombre", text="Figura")
        self.arbol.heading("area", text="Área")
        self.arbol.column("nombre", width=230, anchor="w")
        self.arbol.column("area", width=80, anchor="e")
        self.arbol.grid(row=0, column=0, sticky="nsew")
        self.arbol.bind("<<TreeviewSelect>>", self._al_seleccionar)

        barra = ttk.Scrollbar(
            contenedor_arbol,
            orient="vertical",
            command=self.arbol.yview,
        )
        barra.grid(row=0, column=1, sticky="ns")
        self.arbol.configure(yscrollcommand=barra.set)

        botones = tk.Frame(panel, bg=COLOR_PANEL)
        botones.grid(row=2, column=0, sticky="ew", padx=18, pady=(10, 8))
        _boton(
            botones,
            "Graficar todas",
            self._ver_todas,
            color_fondo=self.info["color"],
        ).pack(side="left")
        _boton(
            botones,
            "Limpiar",
            self._limpiar_seleccion,
            color_fondo="#e8edf4",
            color_texto=COLOR_TEXTO,
        ).pack(side="left", padx=(8, 0))

        self.detalle_titulo = tk.Label(
            panel,
            text="Sin figura seleccionada",
            bg=COLOR_PANEL,
            fg=COLOR_TEXTO,
            font=(FUENTE, 10, "bold"),
            anchor="w",
        )
        self.detalle_titulo.grid(row=3, column=0, sticky="ew", padx=18)

        self.detalle_texto = tk.Label(
            panel,
            text="Selecciona una figura para ver sus datos.",
            bg=COLOR_PANEL,
            fg=COLOR_TEXTO_SUAVE,
            font=FUENTE_NORMAL,
            justify="left",
            anchor="nw",
            wraplength=310,
        )
        self.detalle_texto.grid(row=4, column=0, sticky="ew", padx=18, pady=(4, 18))

        self.plano = PlanoCartesiano(self)
        self.plano.grid(row=1, column=1, sticky="nsew", padx=(10, 28), pady=(0, 24))

    def al_mostrar(self):
        self._refrescar()

    def _refrescar(self):
        """Llena la tabla y el plano con las figuras del tipo de la pantalla."""
        # El grupo ya viene ordenado por área (Merge Sort en _preparar_datos).
        self.items = list(self.app.por_tipo.get(self.clave, []))

        self.arbol.delete(*self.arbol.get_children())
        for indice, item in enumerate(self.items):
            self.arbol.insert(
                "",
                "end",
                iid=str(indice),
                values=(item.nombre, _formato_area(item.area)),
            )

        self.contador.config(text=str(len(self.items)))
        self.subtitulo.config(
            text=(
                f"{self.info['descripcion']} · "
                f"{len(self.items)} figura(s), ordenadas por área."
            )
        )

        if self.items:
            self.arbol.selection_set("0")
            self.arbol.focus("0")
            self._al_seleccionar()
        else:
            self.plano.limpiar(
                f"No hay {self.info['plural'].lower()} en los datos cargados."
            )
            self._mostrar_detalle([])

    def _al_seleccionar(self, _evento=None):
        seleccion = self.arbol.selection()
        seleccionados = []
        for iid in seleccion:
            try:
                indice = int(iid)
            except ValueError:
                continue
            if 0 <= indice < len(self.items):
                seleccionados.append(self.items[indice])

        if not seleccionados:
            self.plano.limpiar(
                f"No hay {self.info['plural'].lower()} seleccionados."
            )
            self._mostrar_detalle([])
            return

        self.plano.mostrar_figuras(
            seleccionados,
            rellenar=len(seleccionados) == 1,
        )
        self._mostrar_detalle(seleccionados)

    def _ver_todas(self):
        if not self.items:
            return
        self.arbol.selection_set(*[str(i) for i in range(len(self.items))])
        self._al_seleccionar()

    def _limpiar_seleccion(self):
        seleccion = self.arbol.selection()
        if seleccion:
            self.arbol.selection_remove(*seleccion)
        self._al_seleccionar()

    def _mostrar_detalle(self, seleccionados):
        if not seleccionados:
            self.detalle_titulo.config(text="Sin figura seleccionada")
            self.detalle_texto.config(
                text="Selecciona una figura de la lista para ver su información."
            )
            return

        if len(seleccionados) == 1:
            item = seleccionados[0]
            vertices = ", ".join(
                f"({_formato_numero(x)}, {_formato_numero(y)})"
                for x, y in item.vertices
            )
            self.detalle_titulo.config(text=item.nombre)
            self.detalle_texto.config(
                text=(
                    f"Tipo: {item.tipo_original}\n"
                    f"Área: {_formato_area(item.area)}\n"
                    f"Vértices: {vertices}\n"
                    f"Aristas: {len(item.aristas)}"
                )
            )
            return

        area_total = sum(_numero_area(item.area) for item in seleccionados)
        nombres = ", ".join(item.nombre for item in seleccionados[:5])
        if len(seleccionados) > 5:
            nombres += "…"
        self.detalle_titulo.config(
            text=f"{len(seleccionados)} figuras seleccionadas"
        )
        self.detalle_texto.config(
            text=(
                f"Área total: {_formato_area(area_total)}\n"
                f"Figuras: {nombres}"
            )
        )

    def seleccionar_nombre(self, nombre):
        for indice, item in enumerate(self.items):
            if item.nombre == nombre:
                iid = str(indice)
                self.arbol.selection_set(iid)
                self.arbol.focus(iid)
                self.arbol.see(iid)
                self._al_seleccionar()
                return


class PantallaResumen(tk.Frame):
    """Pantalla con el conteo general y las figuras ordenadas por área."""

    def __init__(self, master, app):
        super().__init__(master, bg=COLOR_FONDO)
        self.app = app
        self.items = []

        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)

        cabecera = _encabezado(
            self,
            "Resumen general",
            "Conteo por tipo y listado de todas las figuras de menor a mayor área.",
        )
        cabecera.grid(row=0, column=0, columnspan=2, sticky="ew", padx=28, pady=(24, 16))

        panel_tabla = _panel(self)
        panel_tabla.grid(row=1, column=0, sticky="nsew", padx=(28, 10), pady=(0, 24))
        panel_tabla.rowconfigure(2, weight=1)

        self.conteos = tk.Label(
            panel_tabla,
            text="",
            bg=COLOR_PANEL,
            fg=COLOR_TEXTO_SUAVE,
            font=FUENTE_NORMAL,
            justify="left",
            anchor="w",
            wraplength=520,
        )
        self.conteos.grid(row=0, column=0, sticky="ew", padx=18, pady=(16, 8))

        botones = tk.Frame(panel_tabla, bg=COLOR_PANEL)
        botones.grid(row=1, column=0, sticky="ew", padx=18, pady=(0, 8))
        _boton(
            botones,
            "Graficar todas",
            self._ver_todas,
            color_fondo=COLOR_ACENTO,
        ).pack(side="left")
        _boton(
            botones,
            "Graficar seleccionada",
            self._ver_seleccionada,
            color_fondo="#e8edf4",
            color_texto=COLOR_TEXTO,
        ).pack(side="left", padx=(8, 0))

        contenedor_arbol = tk.Frame(panel_tabla, bg=COLOR_PANEL)
        contenedor_arbol.grid(row=2, column=0, sticky="nsew", padx=18, pady=(0, 18))
        contenedor_arbol.columnconfigure(0, weight=1)
        contenedor_arbol.rowconfigure(0, weight=1)

        self.arbol = ttk.Treeview(
            contenedor_arbol,
            columns=("numero", "nombre", "tipo", "area", "vertices"),
            show="headings",
            selectmode="browse",
            height=14,
        )
        self.arbol.heading("numero", text="#")
        self.arbol.heading("nombre", text="Figura")
        self.arbol.heading("tipo", text="Tipo")
        self.arbol.heading("area", text="Área")
        self.arbol.heading("vertices", text="Vértices")
        self.arbol.column("numero", width=36, anchor="center")
        self.arbol.column("nombre", width=150, anchor="w")
        self.arbol.column("tipo", width=150, anchor="w")
        self.arbol.column("area", width=70, anchor="e")
        self.arbol.column("vertices", width=70, anchor="center")
        self.arbol.grid(row=0, column=0, sticky="nsew")
        self.arbol.bind("<<TreeviewSelect>>", self._al_seleccionar)
        self.arbol.bind("<Double-1>", self._abrir_figura)

        barra = ttk.Scrollbar(
            contenedor_arbol,
            orient="vertical",
            command=self.arbol.yview,
        )
        barra.grid(row=0, column=1, sticky="ns")
        self.arbol.configure(yscrollcommand=barra.set)

        self.plano = PlanoCartesiano(self)
        self.plano.grid(row=1, column=1, sticky="nsew", padx=(10, 28), pady=(0, 24))

    def al_mostrar(self):
        """Llena la tabla con todas las figuras, los conteos y el plano."""
        # La lista ya viene ordenada por área (Merge Sort en _preparar_datos).
        self.items = list(self.app.items)

        self.arbol.delete(*self.arbol.get_children())
        for indice, item in enumerate(self.items):
            self.arbol.insert(
                "",
                "end",
                iid=str(indice),
                values=(
                    indice + 1,
                    item.nombre,
                    item.tipo_original,
                    _formato_area(item.area),
                    len(item.vertices),
                ),
            )

        conteos = []
        for tipo in TIPOS:
            cantidad = len(self.app.por_tipo.get(tipo["clave"], []))
            conteos.append(f"{tipo['plural']}: {cantidad}")
        self.conteos.config(text="   ·   ".join(conteos))

        self.plano.mostrar_figuras(self.items, rellenar=False)

    def _items_seleccionados(self):
        resultado = []
        for iid in self.arbol.selection():
            try:
                indice = int(iid)
            except ValueError:
                continue
            if 0 <= indice < len(self.items):
                resultado.append(self.items[indice])
        return resultado

    def _al_seleccionar(self, _evento=None):
        seleccionados = self._items_seleccionados()
        if seleccionados:
            self.plano.mostrar_figuras(seleccionados, rellenar=False)
        else:
            self.plano.mostrar_figuras(self.items, rellenar=False)

    def _ver_todas(self):
        self.plano.mostrar_figuras(self.items, rellenar=False)

    def _ver_seleccionada(self):
        seleccionados = self._items_seleccionados()
        if seleccionados:
            self.plano.mostrar_figuras(seleccionados, rellenar=False)

    def _abrir_figura(self, _evento=None):
        seleccionados = self._items_seleccionados()
        if seleccionados:
            self.app.abrir_figura(seleccionados[0])


# ---------------------------------------------------------------------------
# Aplicación principal
# ---------------------------------------------------------------------------

class Aplicacion(tk.Tk):
    """
    Ventana principal de la aplicación.

    Parámetros:
        figuras: lista de objetos Figura (o una sola Figura). Si es None se
            usan las figuras de demostración.
        listas_puntos: listas de puntos de entrada. Si es None se usan las
            listas de demostración.

    Atributos de datos (los construye ``_preparar_datos``):
        items: todas las figuras como FiguraItem, ordenadas por área con
            Merge Sort.
        por_tipo: diccionario {clave de tipo: lista de FiguraItem}, cada
            lista en orden ascendente de área.
    """

    def __init__(self, figuras=None, listas_puntos=None):
        super().__init__()

        self.title("Analizador de figuras geométricas · ADA")
        self.geometry("1280x800")
        self.minsize(1080, 680)
        self.configure(bg=COLOR_FONDO)

        self._configurar_estilos()

        if listas_puntos is None:
            listas_puntos = _listas_demostracion()
        if figuras is None:
            figuras = _figuras_demostracion()
        elif hasattr(figuras, "puntos") and hasattr(figuras, "tipo"):
            # Se admite una sola Figura además de una lista de figuras.
            figuras = [figuras]

        self.listas_puntos = _normalizar_listas(listas_puntos)
        self.items, self.por_tipo = _preparar_datos(figuras)

        self._construir_interfaz()
        self.mostrar("inicio")

    def _configurar_estilos(self):
        estilo = ttk.Style(self)
        try:
            estilo.theme_use("clam")
        except tk.TclError:
            pass

        estilo.configure(
            "Treeview",
            background=COLOR_PANEL,
            fieldbackground=COLOR_PANEL,
            foreground=COLOR_TEXTO,
            rowheight=28,
            font=FUENTE_NORMAL,
            borderwidth=0,
        )
        estilo.configure(
            "Treeview.Heading",
            background="#eef2f8",
            foreground=COLOR_TEXTO,
            font=(FUENTE, 9, "bold"),
            relief="flat",
            padding=(8, 6),
        )
        estilo.map(
            "Treeview",
            background=[("selected", "#dbeafe")],
            foreground=[("selected", COLOR_TEXTO)],
        )
        estilo.map(
            "Treeview.Heading",
            background=[("active", "#e3e9f2")],
        )

    def _construir_interfaz(self):
        self.columnconfigure(0, weight=0, minsize=224)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        barra = tk.Frame(self, bg=COLOR_SIDEBAR, width=224)
        barra.grid(row=0, column=0, sticky="nsew")
        barra.grid_propagate(False)
        barra.columnconfigure(0, weight=1)
        barra.rowconfigure(2, weight=1)

        marca = tk.Frame(barra, bg=COLOR_SIDEBAR)
        marca.grid(row=0, column=0, sticky="ew", padx=20, pady=(24, 10))
        tk.Label(
            marca,
            text="ADA",
            bg=COLOR_ACENTO,
            fg="#ffffff",
            font=(FUENTE, 11, "bold"),
            padx=8,
            pady=4,
        ).pack(anchor="w")
        tk.Label(
            marca,
            text="Geometría\ninteractiva",
            bg=COLOR_SIDEBAR,
            fg="#ffffff",
            font=(FUENTE, 17, "bold"),
            justify="left",
            anchor="w",
        ).pack(anchor="w", pady=(10, 0))
        tk.Label(
            marca,
            text="Plano cartesiano y figuras",
            bg=COLOR_SIDEBAR,
            fg="#9fb0c7",
            font=FUENTE_PEQUENA,
            anchor="w",
        ).pack(anchor="w", pady=(4, 0))

        navegacion = tk.Frame(barra, bg=COLOR_SIDEBAR)
        navegacion.grid(row=1, column=0, sticky="ew", padx=12, pady=(14, 0))
        navegacion.columnconfigure(0, weight=1)

        self.botones_nav = {}

        def agregar_nav(clave, texto, fila, separador=False, color=None):
            if separador:
                tk.Frame(
                    navegacion,
                    bg="#29405c",
                    height=1,
                ).grid(row=fila, column=0, sticky="ew", pady=(12, 8), padx=8)
                fila += 1

            boton = tk.Button(
                navegacion,
                text=texto,
                command=lambda c=clave: self.mostrar(c),
                bg=COLOR_SIDEBAR,
                fg="#d9e3f0" if color is None else color,
                activebackground=COLOR_SIDEBAR_ACTIVO,
                activeforeground="#ffffff",
                relief="flat",
                bd=0,
                anchor="w",
                padx=16,
                pady=9,
                cursor="hand2",
                font=(FUENTE, 10, "bold" if color else "normal"),
            )
            boton.grid(row=fila, column=0, sticky="ew", pady=1)
            self.botones_nav[clave] = boton
            return fila + 1

        fila = 0
        fila = agregar_nav("inicio", "Inicio", fila)
        fila = agregar_nav("puntos", "Puntos", fila)
        fila = agregar_nav("", "FIGURAS", fila, separador=True)
        for tipo in TIPOS:
            fila = agregar_nav(tipo["clave"], tipo["plural"], fila)
        fila = agregar_nav("resumen", "Resumen y áreas", fila, separador=True)

        pie = tk.Frame(barra, bg=COLOR_SIDEBAR)
        pie.grid(row=2, column=0, sticky="sew", padx=20, pady=20)
        tk.Label(
            pie,
            text="Interfaz Tkinter\nLógica independiente",
            bg=COLOR_SIDEBAR,
            fg="#7f91a8",
            font=FUENTE_PEQUENA,
            justify="left",
            anchor="w",
        ).pack(anchor="w")

        self.contenedor = tk.Frame(self, bg=COLOR_FONDO)
        self.contenedor.grid(row=0, column=1, sticky="nsew")
        self.contenedor.columnconfigure(0, weight=1)
        self.contenedor.rowconfigure(0, weight=1)

        self.pantallas = {}
        self.pantallas["inicio"] = PantallaInicio(self.contenedor, self)
        self.pantallas["puntos"] = PantallaPuntos(self.contenedor, self)

        self.pantallas_figuras = {}
        for tipo in TIPOS:
            pantalla = PantallaFiguras(self.contenedor, self, tipo["clave"])
            self.pantallas[tipo["clave"]] = pantalla
            self.pantallas_figuras[tipo["clave"]] = pantalla

        self.pantallas["resumen"] = PantallaResumen(self.contenedor, self)

        for pantalla in self.pantallas.values():
            pantalla.grid(row=0, column=0, sticky="nsew")

        self.pantalla_actual = None

    def mostrar(self, clave):
        pantalla = self.pantallas.get(clave)
        if pantalla is None:
            return

        for clave_boton, boton in self.botones_nav.items():
            if clave_boton == clave:
                boton.config(bg=COLOR_SIDEBAR_ACTIVO, fg="#ffffff")
            else:
                es_tipo = clave_boton in TIPOS_POR_CLAVE
                boton.config(
                    bg=COLOR_SIDEBAR,
                    fg=TIPOS_POR_CLAVE[clave_boton]["color"] if es_tipo else "#d9e3f0",
                )

        self.pantalla_actual = clave
        pantalla.tkraise()
        pantalla.al_mostrar()

    def abrir_figura(self, item):
        """Abre la pantalla del tipo de figura y selecciona el elemento."""
        if item.clave in self.pantallas_figuras:
            self.mostrar(item.clave)
            self.pantallas_figuras[item.clave].seleccionar_nombre(item.nombre)


def ejecutar_app(figuras=None, listas_puntos=None):
    """
    Inicia la aplicación.

    Parámetros:
        figuras: lista de objetos Figura. Si es None se usan datos de ejemplo.
        listas_puntos: lista de listas de puntos o de diccionarios con
            ``nombre`` y ``puntos``. Si es None se usan datos de ejemplo.
    """
    app = Aplicacion(figuras=figuras, listas_puntos=listas_puntos)
    app.mainloop()


if __name__ == "__main__":
    ejecutar_app()
