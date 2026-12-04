# Bloque `SD` del `llavero.json` — módulo Disponibilidad Comercial

Especificación para quien genera el `llavero.json` de Colombia.

El módulo Disponibilidad Comercial del Llavero necesita tres cosas que el corte
diario no trae hoy. Todo lo demás ya lo resuelve el propio Llavero y **no hay
que duplicarlo**.

> **Actualizado el 04/12/2026.** El **estado de disponibilidad ya no sale de
> aquí**: lo calcula el cargue y llega en `P[codigo].dispEstado`, con seis
> etiquetas (Súper disponible, Alta, Media, Baja, En tránsito, Agotado), según
> la matriz acordada con Abastecimiento que cruza la cantidad en CENDIS con los
> días de inventario. El campo `e` de este bloque y la lista `estados` quedaron
> sin uso. Del Excel mensual el módulo solo sigue necesitando **qué códigos
> componen el portafolio del mes y sus unidades por tienda**.

## Qué NO hay que mandar

El módulo lo saca solo del cargue que ya existe:

| Dato | De dónde lo toma el módulo |
|---|---|
| Foto del producto | `P[codigo].img` |
| Nombre, categoría, línea, sublínea | `P[codigo]` (`n`, `cat`, `lin`, `sub`) |
| CORE / COMPLEMENTO | `P[codigo].cc` |
| Disponible en CENDIS hoy | `S[tienda].inventario[].dispCendis` |
| Unidades en orden de compra y fecha de llegada | `ordenesCompra` y `fechaRecibido` |
| Can Sum de la tienda (unidades) | `S[tienda].inventario[].stock` |
| Can Min de la tienda (mínimo de exhibición) | `S[tienda].inventario[].presencia` |
| Presencia (sí/no) | se deriva: Can Min ≥ 1 |
| Existencia (sí/no) | se deriva: Can Sum ≥ 1 |
| Cobertura del producto en tiendas | se calcula con las unidades de `SD` |
| Resumen de cobertura por estado | se calcula con las unidades de `SD` |

## Qué SÍ hay que mandar

Un bloque nuevo en la raíz del `llavero.json`, al lado de `meta`, `P`, `S`,
`G`, `GP` y `D`:

```json
{
  "SD": {
    "version": 1,
    "periodo": "2026-12",
    "fuente": "261201 Disponibilida Comercial DIC v2 Tiendas.xlsx",
    "generado": "2026-12-02T14:30:00Z",
    "estados": [
      {"n": 1, "t": "Alta disponibilidad", "a": "Impulsar"},
      {"n": 2, "t": "Disponibilidad suficiente", "a": "Vender normal"},
      {"n": 3, "t": "Disponibilidad ajustada", "a": "Vender sin impulsar"},
      {"n": 4, "t": "Disponibilidad limitada", "a": "No impulsar"},
      {"n": 5, "t": "Inactivo con disponibilidad", "a": "Agotar existencias"}
    ],
    "tiendas": ["01","CV","18","24","39","55","65","67","84","85","95",
                "B8","C6","F6","29","B9","45","F7","F8","H1","H4","H9"],
    "rows": [
      {
        "c": "7043031",
        "n": "NOCHERO DONNY NATURAL B",
        "cat": "DORMITORIO",
        "lin": "DOBLE",
        "sub": "NOCHERO",
        "t": "COMPLEMENTO",
        "e": 1,
        "inv": 627,
        "tr": 0,
        "dis": 627,
        "u": [2,0,0,0,0,0,0,2,0,0,0,2,2,0,0,0,0,0,0,2,2,0]
      }
    ]
  }
}
```

### Campos

| Campo | Qué es | Columna del Excel (hoja `Consolidado`) |
|---|---|---|
| `periodo` | mes al que corresponde, `AAAA-MM` | del nombre del archivo |
| `fuente` | nombre del Excel usado | — |
| `estados` | los 5 niveles, con su acción comercial | de la columna G, es fijo |
| `tiendas` | códigos de bodega **en el mismo orden** que los arreglos `u` | encabezados desde la columna L |
| `c` | código del producto, tal cual viene | columna E `Codigo` |
| `n` | nombre | columna F `nombre` |
| `cat`, `lin`, `sub` | categoría, línea, sublínea | columnas A, B, C |
| `t` | `CORE`, `COMPLEMENTO` o `SIN CLASIFICAR` | columna D `TIPO` |
| `e` | número del estado, 1 a 5 | primer carácter de la columna G |
| `inv` | inventario COL de hoy | columna H |
| `tr` | tránsitos que llegan en el mes | columna I |
| `dis` | disponible para el mes | columna J |
| `u` | unidades por tienda, **enteros**, mismo orden que `tiendas` | columnas L en adelante |

### Reglas

1. **`u` y `tiendas` van alineados por posición.** `u[3]` son las unidades de
   `tiendas[3]`. Si una tienda no tiene columna, va `0`, no se omite.
2. **Enteros, no texto.** `u`, `inv`, `tr` y `dis` numéricos. Celda vacía = `0`.
3. **El código va completo.** Hay códigos de 7 y de 10 dígitos
   (`7042630002`). No recortar ni convertir a número: se pierde el cero inicial
   y las variantes.
4. **Un registro por código.** Si el Excel repite un código, se queda el primero.
5. `n`, `cat`, `lin`, `sub` y `t` son **respaldo**: el módulo prefiere el
   maestro `P` y solo usa estos cuando el código no está en `P` (hoy son 65 de
   los 2.002).
6. Si el bloque `SD` no viene, el módulo no aparece en el menú. No rompe nada.
7. El bloque cambia una vez al mes. En los cortes diarios se repite igual.

### Tabla de equivalencia de tiendas

El Excel nombra las tiendas y el Llavero las identifica por código de bodega.
Seis no coinciden por texto:

| Nombre en el Excel | Código en el Llavero | Nombre en el Llavero |
|---|---|---|
| PRINCIPAL | `01` | Principal |
| CUATRO VIENTOS | `CV` | Cuatro Vientos |
| BUCARAMANGA | `18` | Bucaramanga |
| HIPERJAMAR | `24` | Hiper Jamar |
| JAMAR RIOHACHA | `39` | Riohacha |
| MONTERIA | `55` | Monteria |
| JAMAR SINCELEJO | `65` | Sincelejo |
| SAN FELIPE | `67` | San Felipe |
| JAMAR LA PLAZUELA | `84` | La Plazuela |
| SANTA MARTA | `85` | Santa Marta |
| JAMAR NORTE | `95` | Norte |
| JAMAR NORTE BOGOTA | `F7` | Norte Bogota |
| JAMAR FABRICATO | `F8` | Fabricato |
| JAMAR EL EDEN | `H1` | El Eden |
| JAMAR CRA 30 | `H4` | Jamar Cra 30 |
| JAMAR SANTA BARBARA | `H9` | Santa Bárbara |
| ALMACEN VALLEDUPAR LOPERENA | `45` | Valledupar |
| JAMAR CC FLORIDA | `F6` | Florida CC |
| JAMAR LOS MOLINOS | `C6` | Molinos |
| JAMAR PLAZA DE LAS AMERICAS | `B9` | Las Americas |
| JAMAR MEDELLIN | `B8` | Mayorca |
| JAMAR SUR | `29` | Trinitarias |

Esta tabla quedó **confirmada contra el propio corte**: el bloque `D.map` del
`llavero.json` trae la equivalencia entre el código del Llavero y el del
sistema comercial, y coincide con todas las filas (`B8` → `A3` Medellín,
`29` → `B5` Sur, `CV` → `10`, `C6` → `A8`, `F6` → `B4`, `45` → `F6`). Ya no
hay nada deducido aquí.

Si llega un Excel con una tienda que no esté en esta tabla, **no inventar el
código**: es mejor que el proceso falle y se avise.

### Cómo comprobar que quedó bien

En la consola del Llavero, con el cargue nuevo:

```js
DB.SD.rows.length          // 2002
DB.SD.tiendas.length       // 22, igual que DB.SD.rows[0].u.length
LlaveroDisponibilidadComercial.datos().periodo
```

La cobertura de una tienda tiene que dar parecido a la hoja
`Resumen Cobertura` del Excel (±3 puntos, por los días de diferencia entre el
corte y el Excel).

## Mientras tanto

El módulo también lee un archivo suelto `data/superdisponible.json` con esta
misma estructura, que se genera con:

```
python -I herramientas/superdisponible.py "ruta/al/Excel.xlsx"
```

Sirve para probar sin esperar al cargue. Cuando el `llavero.json` traiga el
bloque `SD`, ese tiene prioridad y el archivo suelto se puede borrar.

### Nota sobre Can Min, presencia y existencia

La tabla del consolidado muestra, al lado de las unidades de la tienda, el
**Can Min**, la **presencia** y la **existencia**, que es lo que usa Comercial
en la hoja `Presencias` del Excel. Nada de eso hay que mandarlo en el bloque
`SD`:

- **Can Sum** es el `stock` de la fila de inventario de la tienda.
- **Can Min** es el campo `presencia` de esa misma fila, y cuando la tienda no
  tiene fila del producto se busca en el bloque `GP` del corte, que trae
  `[canSum, canMin]` de todo lo que la tienda debería manejar, incluido lo que
  tiene en cero. `GP` está indexado con los códigos del sistema comercial, así
  que la equivalencia la da `D.map`. Se comprobó contra la
  columna `CAN MIN SUM` de la hoja `Presencias`: coincide en 13.945 de 13.952
  posiciones tienda-código, y las siete que no, son el día de diferencia entre
  el corte y el Excel.
- **Presencia** es `TIENEMIN` del Excel, que es exactamente `Can Min >= 1`.
- **Existencia** es `INVENTARIO` del Excel, que es exactamente `Can Sum >= 1`.

Como salen del corte, se refrescan todos los días solos.
