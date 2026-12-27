# Especificación técnica del lenguaje `.agent`

## 1. Tokens

| Token        | Lexema de ejemplo        | Descripción                              |
|--------------|--------------------------|------------------------------------------|
| ORGANIZACION | `ORGANIZACION`           | Palabra reservada (inicio bloque org)    |
| AGENTE       | `AGENTE`                 | Palabra reservada (inicio bloque agente) |
| SUPERVISA    | `SUPERVISA`              | Palabra reservada (relación)             |
| COMUNICA     | `COMUNICA`               | Palabra reservada (relación)             |
| TAREA        | `TAREA`                  | Palabra reservada (inicio bloque tarea)  |
| IDENT        | `coordinador`, `org_lfp` | Identificador (letras, dígitos, `_`)     |
| STRING       | `"Hola mundo"`           | Cadena entre comillas dobles             |
| LBRACE       | `{`                      | Llave izquierda                          |
| RBRACE       | `}`                      | Llave derecha                            |
| COLON        | `:`                      | Dos puntos                               |
| SEMICOLON    | `;`                      | Punto y coma                             |
| ARROW        | `->`                     | Flecha de relación                       |
| EOF          | (fin de archivo)         | Fin de la entrada                        |

### Caracteres ignorados
Espacios (` `), tabuladores (`\t`), saltos de línea (`\n`, `\r`) y
retornos de carro separan tokens pero no se reportan.

### Reglas del AFD (informal)
- Estado inicial `q0`.
- Si el carácter es espacio/tab/salto → permanece en `q0`.
- Si es `{`, `}`, `:`, `;` → emite token y vuelve a `q0`.
- Si es `-` → va a `qDASH`; si el siguiente es `>` emite ARROW; si no, error léxico.
- Si es `"` → va a `qSTRING`; consume hasta `"`; si encuentra `\n` o EOF → error "cadena sin cerrar".
- Si es letra (incluye acentos, p.ej. `ó` en `descripción`) o `_` → va a `qIDENT`;
  consume letras/dígitos/`_`; al terminar, si el lexema es una palabra reservada
  (ORGANIZACION, AGENTE, SUPERVISA, COMUNICA, TAREA) emite ese token; si no, emite IDENT.
- Cualquier otro carácter → error léxico "carácter inválido".

## 2. Gramática libre de contexto (GLC)



> Nota: la gramática completa (con los tokens concretos) se encuentra
> en `src/parser.py`, donde cada función corresponde a una producción.

## 3. Reglas de consistencia (semántica)

1. `ORGANIZACION`: el `IDENT` debe ser único entre organizaciones.
2. `AGENTE`: el `IDENT` debe ser único entre agentes.
3. `AGENTE.organizacion` debe referenciar una organización existente.
4. `SUPERVISA`: `id1 ≠ id2`; cada agente puede tener **como máximo un**
   supervisor directo; el grafo de supervisión no debe tener ciclos.
5. `COMUNICA`: `id1 ≠ id2`; se permiten ambas direcciones declarando dos
   flechas; no lleva etiqueta.
6. `TAREA`: `asignada_a` debe referenciar un agente existente; el `IDENT`
   de la tarea debe ser único entre tareas.
7. Cualquier referencia a un identificador que no existe → error de
   consistencia con fila y columna del lexema infractor.