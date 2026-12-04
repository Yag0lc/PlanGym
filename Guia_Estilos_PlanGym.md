# Guía de estilos de PlanGym

## Identidad visual

PlanGym utiliza una interfaz oscura con acentos índigo y violeta. El dashboard usa un fondo casi negro para priorizar las tarjetas de actividad; la pantalla de acceso usa fondos azul marino para distinguir el espacio de bienvenida.

## Colores

| Uso | Valor | Variable |
|---|---:|---|
| Acento principal | `#6366F1` | `--primary` / `--accent-primary` |
| Acento principal al pasar el cursor | `#4F46E5` | `--primary-hover` |
| Acento secundario | `#8B5CF6` | `--accent-secondary` |
| Éxito | `#22C55E` / `#10B981` | `--success` |
| Error | `#EF4444` | `--danger` / `--error` |
| Advertencia | `#F59E0B` | `--warning` |
| Información y foco | `#3B82F6` | `--info` |
| Fondo del dashboard | `#0F0F0F` | `--bg-page` |
| Fondo de panel | `#1A1A1A` | `--bg-panel` |
| Tarjeta | `#202020` / `#1A2347` | `--bg-card` |

Los valores se definen como propiedades CSS en `:root` en las hojas de estilo de cada superficie.

## Tipografía y espaciado

Se utilizan dos familias: Inter en la página de acceso y Arial en el dashboard. La escala usa tamaños relativos y los espaciados frecuentes se expresan con las propiedades `--space-1` a `--space-4` (4, 8, 12 y 16 px).

## Iconografía

La interfaz usa un conjunto local de iconos **Lucide 1.8.0** en SVG para evitar depender de una fuente de iconos externa. Los iconos se cargan desde `app/static/icons/lucide.svg`, comparten trazo de 2 px y heredan el color del texto. La licencia ISC se conserva junto al conjunto en `app/static/icons/LICENSE-lucide.txt`.

## Componentes

- Botón principal índigo con cambio de color y elevación al pasar el cursor.
- Botón secundario oscuro y botón de peligro rojo para acciones destructivas.
- Formularios con borde de foco visible, etiquetas asociadas y validación del navegador.
- Tarjetas oscuras con borde sutil; las tarjetas interactivas destacan el borde al pasar el cursor.
- Los controles desactivados reducen su opacidad y muestran el cursor de estado.

## Adaptación a pantalla

| Superficie | Punto de cambio | Ajuste |
|---|---:|---|
| Dashboard | 900 px | La barra lateral pasa a disposición horizontal y las tarjetas se apilan. |
| Dashboard | 520 px | Se reduce el relleno y las cuadrículas pasan a una columna. |
| Página de acceso | 1024 px | Las dos columnas pasan a una disposición vertical. |
| Página de acceso | 768 px | El contenido de bienvenida se centra para pantallas pequeñas. |

## Interacción y accesibilidad

Los cambios de estado usan transiciones breves. Los controles interactivos muestran un contorno visible con `:focus-visible`; los iconos decorativos se ocultan a lectores de pantalla y los botones solo con icono tienen una etiqueta accesible.
