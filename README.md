# Control de reembolsos con Power Automate y SharePoint

Flujo que lee los gastos de una lista de SharePoint, aprueba solo los que cumplen las reglas, envía al jefe los que necesitan una decisión y deja registrado cada resultado.

Nació como mi trabajo integrador del curso de Power Automate en Data Academy. El caso, Distribuidora Andina, y todos los datos son ficticios.

![Ejecución real del flujo en Power Automate](imagenes/ejecucion-real.png)

*Ejecución del 29 de diciembre de 2026. La imagen une dos tramos de la misma pantalla para mostrar completa la rama de aprobación.*

## Qué resuelve

Revisar reembolsos a mano toma tiempo, deja pasar facturas repetidas y no siempre queda constancia de quién decidió. El flujo aplica siempre las mismas reglas:

| Situación | Qué hace |
|---|---|
| El total del día es de S/ 200 o menos y no hay facturas repetidas | Aprueba automáticamente |
| El total del día supera S/ 200 | Pide aprobación al jefe |
| La misma persona ya registró esa factura, hoy o en días anteriores | Pide aprobación al jefe, con una advertencia |
| Falta el monto u otro dato obligatorio | Marca el gasto como Incompleto |

El total se calcula por colaborador y por fecha, así que varios gastos pequeños del mismo día se suman.

## Cómo funciona

```mermaid
flowchart TD
    L[(Lista de SharePoint)] --> A[Todos los días, 5 p. m. hora de Perú]
    A --> I[Marca los gastos incompletos]
    I --> B[Agrupa por colaborador y fecha]
    B --> C[Suma el total y busca facturas repetidas en toda la lista]
    C --> D{¿Supera S/ 200 o hay repetidas?}
    D -- No --> E[Aprobado automáticamente]
    D -- Sí --> F[En revisión: decide el jefe]
    F -- Aprueba --> G[Aprobado]
    F -- Rechaza --> H[Rechazado, con comentario]
    E --> S[Actualiza la lista y envía los correos]
    G --> S
    H --> S
```

En la lista quedan el estado, el total del día, el motivo de la revisión, quién resolvió, su comentario y la fecha.

![Resultados en la lista de SharePoint](imagenes/lista-resultados.png)

## Detalles técnicos

- **Una sola aprobación por persona y fecha:** las claves únicas se obtienen con `union()` sobre `CodigoUsuario|FechaGasto`.
- **Aprobaciones en paralelo:** si el jefe tarda con una persona, las demás no esperan.
- **Recuperación ante fallas:** los ámbitos `Try` y `Catch` devuelven a Pendiente los gastos que quedaron a medias, avisan por correo y marcan la ejecución como fallida.
- **Rastreo:** cada gasto guarda el identificador de la ejecución que lo procesó.
- **Lista reproducible:** un segundo flujo crea la lista con sus columnas y carga los datos de prueba.

## Pruebas

Se hicieron el 29 de diciembre de 2026 con 20 gastos ficticios. Los resultados se comprobaron en la lista, en los correos y en el historial de ejecución.

| Prueba | Resultado |
|---|---|
| 1. Dieciséis gastos con todos los casos | Seis grupos aprobados automáticamente, cuatro enviados al jefe y un gasto incompleto |
| 2. Factura cobrada en una fecha anterior | Detectada y enviada al jefe, que la rechazó |
| 3. Falla provocada | Avisó por correo, devolvió el gasto a Pendiente y la siguiente ejecución lo resolvió |
| 4. Sin gastos pendientes | Terminó en 6 segundos y no envió correos |

Casos límite de la prueba 1:

| Caso | Total | Resultado |
|---|---:|---|
| Dos gastos que suman justo el límite | S/ 200.00 | Automático |
| Dos gastos que lo pasan por poco | S/ 200.50 | Al jefe |
| S/ 150 en dos fechas distintas | S/ 150.00 cada una | Automáticos, no se suman |
| Mismo número de factura en dos personas | S/ 60 y S/ 200 | Automáticos, no se considera repetida |

## Cómo importarlo

Necesitas un sitio de SharePoint donde puedas crear listas y una cuenta de Outlook.com.

1. Descarga este repositorio y, con Python 3, escribe tu sitio y tus correos en la solución:

   ```bash
   python solucion/configurar.py --sitio https://TUEMPRESA.sharepoint.com/sites/TUSITIO --jefe jefe@tuempresa.com --administracion admin@tuempresa.com --colaborador pruebas@tuempresa.com
   ```

2. En [Power Automate](https://make.powerautomate.com), entra a **Soluciones** e importa `solucion/ReembolsosSharePoint-listo.zip`.
3. Conecta tus cuentas de **SharePoint**, **Aprobaciones** y **Outlook.com**.
4. Activa y ejecuta **C4-03 Preparar lista de gastos** con el lote `1`. Crea la lista `ReembolsosGastos` y carga los ejemplos.
5. Activa y ejecuta **C4-03 Control de reembolsos con SharePoint**.

El lote `2` prueba la factura repetida y el lote `3` la falla: para provocarla, cambia `ProbarFalla` de `NO` a `SI`.

## Límites conocidos

- Lee hasta 5000 elementos por consulta. Una lista más grande necesitaría paginación.
- La factura repetida se busca por colaborador y número, sin considerar al proveedor.
- Una aprobación espera al jefe hasta 28 días.

## Tecnologías

Power Automate, SharePoint, Aprobaciones de Microsoft y Outlook.com.

## Contenido

- `solucion/`: solución para importar, script de configuración y los mismos archivos descomprimidos en `src/`.
- `imagenes/`: capturas reales de la ejecución y de la lista.
- `version-inicial/`: primera entrega, con los gastos escritos dentro del flujo.
