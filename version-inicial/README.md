# Versión inicial: gastos escritos dentro del flujo

Primera entrega del trabajo integrador. La versión actual, que lee los gastos de SharePoint, está en el [README principal](../README.md).

Flujo que revisa a diario los gastos de los colaboradores, aprueba solo los que cumplen las reglas y envía al jefe los que necesitan una decisión.

Es mi trabajo integrador del curso de Power Automate en Data Academy. El caso, Distribuidora Andina, y sus datos son ficticios.

![Diagrama del flujo](imagen-flujo.png)

## Qué resuelve

Revisar reembolsos a mano toma tiempo y deja pasar facturas repetidas. El flujo aplica siempre las mismas reglas:

| Situación | Qué hace |
|---|---|
| El total es de S/ 200 o menos y no hay facturas repetidas | Se aprueba automáticamente |
| El total supera S/ 200 | Pide aprobación al jefe |
| La misma persona registró una factura más de una vez | Pide aprobación al jefe, con una advertencia |

El total se calcula por colaborador y por fecha, así que varios gastos pequeños del mismo día se suman.

## Cómo funciona

```mermaid
flowchart TD
    A[Todos los días, 5 p. m. hora de Perú] --> B[Agrupa los gastos por colaborador y fecha]
    B --> C[Suma el total y busca facturas repetidas]
    C --> D{¿Supera S/ 200 o hay repetidas?}
    D -- No --> E[Aprobación automática]
    D -- Sí --> F[Aprobación del jefe]
    F -- Aprueba --> G[Correo a administración y al colaborador]
    F -- Rechaza --> H[Correo al colaborador con el comentario del jefe]
    E --> G
```

## Detalles técnicos

- **Una sola aprobación por persona y fecha:** las claves únicas se obtienen con `union()` sobre `CodigoUsuario|FechaGasto`.
- **Variables sin interferencias:** el bucle que suma los totales procesa un elemento a la vez.
- **Aprobaciones en paralelo:** si el jefe tarda con una persona, las demás no esperan.
- **Manejo de errores:** los ámbitos `Try` y `Catch` avisan por correo qué paso falló y marcan la ejecución como fallida.

## Prueba con datos de ejemplo

Los gastos están escritos en la acción `Gastos`. Estos son los resultados de la prueba del 23 de diciembre de 2026, según los correos que envió el flujo:

| Colaborador | Total | Regla aplicada | Resultado |
|---|---:|---|---|
| Luis Mena | S/ 80 | Dentro del límite | Aprobado automáticamente |
| Carla Díaz | S/ 350 | Supera S/ 200 | Aprobado por el jefe |
| Jorge Ruiz | S/ 500 | Supera S/ 200 | Rechazado por el jefe, con comentario |
| Marta Lara | S/ 80 | Factura repetida | Aprobado por el jefe |
| Pedro Soto | S/ 200 | Dentro del límite | Aprobado automáticamente |

También se probó una falla provocada: el flujo avisó por correo que el error ocurrió en `SimularFalla`.

## Cómo importarlo

1. Descarga [`solucion/ControlDeReembolsos.zip`](solucion/ControlDeReembolsos.zip).
2. En [Power Automate](https://make.powerautomate.com), entra a **Soluciones** e importa el archivo.
3. Conecta tus cuentas de **Aprobaciones** y **Outlook.com**.
4. Cambia las direcciones `@example.com` de `CorreoJefe`, `CorreoAdministracion` y `Gastos` por direcciones reales.
5. Guarda, activa el flujo y pruébalo.

Para probar el manejo de errores, cambia `ProbarFalla` de `NO` a `SI`.

## Contenido

- `solucion/ControlDeReembolsos.zip`: solución para importar.
- `solucion/src/`: los mismos archivos descomprimidos, para leerlos en GitHub.

