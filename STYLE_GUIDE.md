# Style Guide — Job Application Assistant

> Guia de estilo para el dashboard y todos los documentos visuales del proyecto.
> Basado en principios de diseno flat, minimalismo y coherencia de marca.

---

## 1. Identidad de Marca

**Nombre:** Job Application Assistant
**Proposito:** Automatizacion de busqueda de empleo y preparacion de candidaturas
**Valores:** Eficiencia, claridad, profesionalismo,technica

**Tono visual:** Limpio, profesional, confiable. Sin elementos decorativos innecesarios.
**Tono de voz:** Directo, tecnico, sin rodeos. Espanol para UI, ingles para contenido tecnico.

---

## 2. Paleta de Colores

### Colores Principales

| Nombre         | HEX       | RGB              | Uso                              |
|----------------|-----------|------------------|----------------------------------|
| Blue Primary   | `#2563eb` | 37, 99, 235      | Acentos principales, links, botones primarios |
| Blue Light     | `#eff6ff` | 239, 246, 255    | Fondos de acento suave           |
| Blue Hover     | `#1d4ed8` | 29, 78, 216      | Hover de acentos azules          |
| White          | `#ffffff` | 255, 255, 255    | Fondo principal, cards           |
| Off White      | `#f7f9fc` | 247, 249, 252    | Fondo de pagina                  |
| Border         | `#e2e8f0` | 226, 232, 240    | Bordes generales                 |

### Colores de Texto

| Nombre         | HEX       | Uso                              |
|----------------|-----------|----------------------------------|
| Primary        | `#1a202c` | Titulos, texto principal         |
| Secondary      | `#64748b` | Descripciones, labels secundarios|
| Muted          | `#94a3b8` | Timestamps, notas, metadata      |

### Colores de Estado

| Estado      | Color      | Fondo         | HEX Fondo  |
|-------------|------------|---------------|------------|
| Pendiente   | Blue       | `#eff6ff`     | Blue Light |
| Enviada     | Yellow     | `#fffbeb`     | Yellow Light|
| Entrevista  | Purple     | `#f5f3ff`     | Purple Light|
| Oferta      | Green      | `#f0fdf4`     | Green Light |
| Rechazada   | Red        | `#fef2f2`     | Red Light   |

### Colores de Sector

| Sector          | Color   | HEX       |
|-----------------|---------|-----------|
| Ciberseguridad  | Red     | `#dc2626` |
| Software Dev    | Blue    | `#2563eb` |

### Paleta Completa CSS

```css
:root {
    --bg-primary: #ffffff;
    --bg-secondary: #f7f9fc;
    --border: #e2e8f0;
    --text-primary: #1a202c;
    --text-secondary: #64748b;
    --text-muted: #94a3b8;
    --blue: #2563eb;
    --blue-light: #eff6ff;
    --blue-hover: #1d4ed8;
    --green: #16a34a;
    --green-light: #f0fdf4;
    --yellow: #d97706;
    --yellow-light: #fffbeb;
    --red: #dc2626;
    --red-light: #fef2f2;
    --purple: #7c3aed;
    --purple-light: #f5f3ff;
}
```

---

## 3. Tipografia

### Fuentes

| Uso              | Font Family           | Peso    | Tamano  |
|------------------|-----------------------|---------|---------|
| UI General       | Inter                 | 400-700 | 13-14px |
| Monospace/Datos  | JetBrains Mono        | 400-500 | 12-13px |
| CVs (LaTeX)      | Latin Modern Roman    | 400     | 10-11pt |
| Cover Letters    | Raleway (via cover.cls)| 400    | 11pt    |

### Jerarquia Tipografica

| Nivel | Uso               | Tamano | Peso   | Color          |
|-------|--------------------|--------|--------|----------------|
| H1    | Titulo principal   | 22px   | 700    | text-primary   |
| H2    | Titulos de card    | 14px   | 600    | text-primary   |
| Body  | Texto general      | 13px   | 400    | text-primary   |
| Small | Labels, metadata   | 11-12px| 500    | text-secondary |
| Mono  | Datos, numeros     | 12-28px| 700    | blue/green/etc |

### Recomendaciones

- No usar mas de 2 familias tipograficas en la UI
- Interlineado de 1.5 para texto del cuerpo
- No abusar de negrita (solo para titulos y datos clave)
- Minimo 11px para texto legible
- Monospace solo para datos estructurados (numeros, codigos, URLs)

---

## 4. Iconografia

### Sistema de Iconos

Se utilizan SVGs inline para todos los iconos de la UI. Estilo: stroke-based, 2px stroke, round caps.

| SVG Icon                          | Uso                    | Contexto           |
|-----------------------------------|------------------------|--------------------|
| Briefcase (rect + path)           | Logo principal         | Header             |
| Mail (rect + path)                | Email/Enviar           | Boton send emails  |
| Crosshair (circles)               | Buscar por perfil      | Busqueda personalizada |
| Search (circle + line)            | Buscar                 | Boton buscar todo  |
| Shield (path)                     | Ciberseguridad         | Filtro sector      |
| Code (polyline)                   | Desarrollo             | Filtro sector      |
| File (path + polyline)            | Documento/CV           | Importar CV        |
| Clipboard (path + rect)           | Documento              | Stat total         |
| Check circle (path + polyline)    | Completado             | Status applied     |
| Clock (circle + polyline)         | Pendiente              | Status found       |
| Target (circles)                  | Entrevista             | Status interview   |
| Trophy (path)                     | Oferta                 | Status offer       |
| Bar chart (lines)                 | Sectores               | Card title         |
| Activity (polyline)               | Pipeline               | Card title         |
| Code brackets (polyline)          | Stack                  | Card title         |
| LinkedIn (rect + circle + path)   | Perfil                 | Card title         |

### Iconos SVG (Footer)

- GitHub: SVG inline, 14x14px, `fill="currentColor"`
- LinkedIn: SVG inline, 14x14px, `fill="currentColor"`
- Siempre con `target="_blank"` y `rel="noopener"`

### Recomendaciones

- Todos los iconos en SVG inline (sin dependencias externas)
- Estilo consistente: stroke-based, 2px stroke, round linecap/linejoin
- Tamano: 14-16px para iconos inline, 18-22px para headers/logo
- Color: hereda del padre via `currentColor` o define explicitamente en el SVG
- Los iconos deben ser comprensibles sin texto adicional
- Alternativas de texto (aria-label) para accesibilidad

---

## 5. Componentes

### Botones

```css
/* Boton base */
.action-btn {
    padding: 10px 18px;
    border: 1.5px solid var(--border);
    border-radius: 8px;
    background: white;
    font-size: 13px;
    font-weight: 600;
    font-family: 'Inter', sans-serif;
    transition: all 0.15s;
}

/* Variantes */
.btn-send    { border-color: #bbf7d0; background: var(--green-light); color: var(--green); }
.btn-search  { border-color: #bfdbfe; background: var(--blue-light); color: var(--blue); }
.btn-import  { border-color: #ddd6fe; background: var(--purple-light); color: var(--purple); }
```

**Reglas:**
- Hover: cambiar background a tono mas saturado, mantener border
- Disabled: opacity 0.4, cursor not-allowed
- Sin sombras (flat design)
- Border-radius consistente: 6-8px

### Cards

```css
.card {
    background: white;
    border: 1.5px solid var(--border);
    border-radius: 10px;
}
```

**Reglas:**
- Sin sombras (flat design)
- Borde sutil de 1.5px
- Border-radius: 10px
- Padding interno: 16-20px
- Header con borde inferior separador

### Stat Cards

```css
.stat-card {
    border-left: 3px solid [color-according-to-type];
}
```

**Reglas:**
- Sin gradientes (flat design)
- Borde izquierdo de color como indicador visual
- Icono en fondo color claro del mismo tono
- Valor en mono font, color del estado
- Label en uppercase, tamano pequeno

### Tags/Badges

```css
.status-tag {
    padding: 3px 9px;
    border-radius: 5px;
    font-size: 10px;
    font-weight: 700;
    text-transform: uppercase;
}
```

**Reglas:**
- Fondo claro del color + texto del color
- Border-radius: 5px
- Siempre uppercase para legibilidad rapida

### Filtros

```css
.filter-btn {
    padding: 5px 12px;
    border: 1.5px solid var(--border);
    border-radius: 6px;
    background: white;
}

.filter-btn.active {
    background: var(--blue);
    border-color: var(--blue);
    color: white;
}
```

**Reglas:**
- Activo: fondo del color, texto blanco
- Inactivo: fondo blanco, borde sutil
- Transition: 0.15s

---

## 6. Layout

### Grid Principal

```
+------------------------------------------+
|              HEADER (flex)               |
+------------------------------------------+
|         ACTIONS BAR (flex wrap)          |
+------------------------------------------+
|  STATS GRID (5 columnas, gap: 14px)     |
+------------------------------------------+
|                    |                      |
|   TABLE (1fr)      |   SIDEBAR (360px)  |
|                    |   - Pipeline        |
|                    |   - Sectores        |
|                    |   - Tech Stack      |
|                    |   - LinkedIn        |
|                    |   - Search Results  |
+------------------------------------------+
|              FOOTER (flex)               |
+------------------------------------------+
```

### Breakpoints

- 1200px: Sidebar debajo de tabla
- 768px: Stats en 2 columnas, tabla simplificada

### Espaciado

| Elemento        | Margen/Padding |
|-----------------|----------------|
| Container       | 32px           |
| Entre cards     | 20px           |
| Stat grid gap   | 14px           |
| Card padding    | 16-20px        |
| Row padding     | 12px           |
| Boton padding   | 10px 18px      |

---

## 7. Principios de Diseno

### Flat Design

- Sin sombras (box-shadow) en elementos normales
- Sin gradientes en fondos de componente
- Sin efectos 3D o perspectiva
- Colores planos y solidos
- Bordes sutiles para definir estructura

### Minimalismo

- Solo informacion esencial visible
- Sin decoracion innecesaria
- Espaciado generoso (whitespace)
- Jerarquia clara通过 tamano y color

### Contraste y Legibilidad

- Texto oscuro (#1a202c) sobre fondo blanco
- Colores de estado con suficiente contraste (WCAG AA)
- Monospace para datos que deben escanearse rapido

### Consistencia

- Mismos border-radius en mismos tipos de elemento
- Mismos colores para mismos estados en toda la UI
- Mismas fuentes en mismos contextos
- Sin animaciones excesivas (solo transitions de 0.15s)

---

## 8. Referencias

- **Material Design** (Google) — Sistema de componentes
- **Apple Human Interface Guidelines** — Minimalismo y legibilidad
- **WCAG 2.1** — Accesibilidad y contraste
- **Eniun: Guia de estilo en diseno de interfaces web** — Teoria del color y tipografia

---

*Documento vivo — Ultima actualizacion: Julio 2026*
