# Manual Técnico de Instalación y Estructura de Código
## Chekeo Camion - Sistema de Gestión de Inventarios

---

**Versión del Documento:** 1.0  
**Fecha:** 2024  
**Sistema:** Chekeo Camion v1.0  
**Lenguaje:** Python 3.8+

---

## Índice

1. [Requisitos del Sistema](#1-requisitos-del-sistema)
2. [Instalación](#2-instalación)
3. [Estructura del Proyecto](#3-estructura-del-proyecto)
4. [Configuración](#4-configuración)
5. [Ejecución](#5-ejecución)
6. [Compilación a Ejecutable](#6-compilación-a-ejecutable)
7. [Dependencias](#7-dependencias)
8. [Troubleshooting](#8-troubleshooting)
9. [Anexos](#9-anexos)

---

## 1. Requisitos del Sistema

### 1.1 Requisitos Mínimos

#### Sistema Operativo
- **Windows:** 7 o superior (64 bits recomendado)
- **Linux:** Ubuntu 18.04+ / Debian 10+ / Fedora 30+ (con GUI)
- **macOS:** 10.13 (High Sierra) o superior

#### Software Base
- **Python:** 3.8 o superior (recomendado 3.10+)
- **pip:** Versión 20.0 o superior
- **Git:** Opcional (para clonar repositorio)

#### Hardware
- **RAM:** Mínimo 2 GB (recomendado 4 GB)
- **Espacio en disco:** 500 MB libres
- **Resolución:** Mínimo 1280x720 píxeles

### 1.2 Dependencias del Sistema

#### Windows
- Microsoft Visual C++ Redistributable 2015-2022 (normalmente incluido con Python)
- Acceso a Internet para descargar paquetes (primera instalación)

#### Linux
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install python3 python3-pip python3-tk

# Fedora
sudo dnf install python3 python3-pip python3-tkinter
```

#### macOS
- Xcode Command Line Tools (instalación automática con Homebrew)
```bash
xcode-select --install
```

---

## 2. Instalación

### 2.1 Instalación desde Código Fuente

#### Paso 1: Obtener el Código

**Opción A: Clonar Repositorio (si está en Git)**
```bash
git clone <url-del-repositorio>
cd inventory_app
```

**Opción B: Descomprimir Archivo ZIP**
```bash
# Descomprimir el archivo inventory_app.zip
# Navegar al directorio
cd inventory_app
```

#### Paso 2: Crear Entorno Virtual (Recomendado)

**Windows:**
```powershell
# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
.\venv\Scripts\activate
```

**Linux/macOS:**
```bash
# Crear entorno virtual
python3 -m venv venv

# Activar entorno virtual
source venv/bin/activate
```

#### Paso 3: Instalar Dependencias

**Crear archivo requirements.txt** (si no existe):
```txt
customtkinter>=5.2.0
pandas>=2.0.0
openpyxl>=3.1.0
```

**Instalar dependencias:**
```bash
# Con pip
pip install -r requirements.txt

# O instalar individualmente
pip install customtkinter pandas openpyxl
```

**Verificar instalación:**
```bash
pip list
```

#### Paso 4: Verificar Instalación

```bash
# Ejecutar aplicación en modo desarrollo
python run_app.py
```

Si la aplicación se abre correctamente, la instalación fue exitosa.

### 2.2 Instalación desde Ejecutable (Windows)

1. **Descargar** el archivo `ChekeoCamion.exe` del directorio `dist/ChekeoCamion/`
2. **Ejecutar** el instalador o extraer a una carpeta
3. **Ejecutar** `ChekeoCamion.exe` directamente

**Nota:** No requiere instalación de Python ni dependencias adicionales.

---

## 3. Estructura del Proyecto

### 3.1 Estructura de Directorios

```
inventory_app/
│
├── bootstrap.py              # Configuración inicial de sys.path
├── run_app.py                # Punto de entrada principal
├── run_app.spec              # Configuración PyInstaller
├── config.toml               # Archivo de configuración
├── icon.ico                  # Ícono de la aplicación
│
├── core/                     # Lógica de negocio principal
│   ├── __init__.py
│   │
│   ├── data/                 # Capa de datos
│   │   ├── __init__.py
│   │   ├── models.py         # Modelos de datos (Articulo, Inventario)
│   │   └── validator.py      # Validación y carga desde Excel
│   │
│   └── logic/                # Lógica de negocio
│       ├── __init__.py
│       ├── comparer.py       # Comparación y escaneo
│       ├── reporter.py       # Generación de reportes
│       └── alias_resolver.py # Resolución de alias (vacío)
│
├── gui/                      # Interfaz gráfica de usuario
│   ├── __init__.py
│   ├── main_app.py           # Aplicación principal GUI
│   └── ui_builder.py         # Constructor de UI (no utilizado)
│
├── system/                   # Utilidades del sistema
│   ├── __init__.py
│   ├── audit.py              # Sistema de logging
│   └── config_manager.py     # Gestor de configuración
│
├── logs/                     # Archivos de log
│   ├── app_YYYYMMDD.log      # Logs diarios de la aplicación
│   └── auditoria.log         # Log de auditoría
│
├── tests/                    # Pruebas unitarias
│   ├── test_alias_resolver.py
│   ├── test_audit.py
│   ├── test_comparer.py
│   ├── test_reporter.py
│   └── test_validator.py
│
├── build/                    # Archivos de compilación temporal
│   └── run_app/
│
├── dist/                     # Distribución compilada
│   └── ChekeoCamion/
│       └── _internal/        # Librerías internas del ejecutable
│
├── backup_inventarios.json   # Backup automático de sesiones
│
└── requirements.txt          # Dependencias Python (crear si no existe)
```

### 3.2 Descripción de Archivos Principales

#### 3.2.1 Archivos de Entrada

**`run_app.py`**
- Punto de entrada principal de la aplicación
- Inicializa el bootstrap y lanza la GUI
- Maneja errores críticos de inicio

**`bootstrap.py`**
- Configura `sys.path` para imports correctos
- Crítico para ejecutables compilados
- Debe importarse antes que otros módulos del proyecto

#### 3.2.2 Capa de Datos (`core/data/`)

**`models.py`**
- Define clases `Articulo` e `Inventario` usando `@dataclass`
- Modelos de dominio del negocio
- Incluye método `get_articulo()` para búsqueda

**`validator.py`**
- Función `cargar_inventario_excel()`: Carga inventarios desde Excel
- Funciones de normalización: `normalizar_codigo()`, `normalizar_texto_columna()`
- Detección automática de columnas en archivos Excel
- Validación y filtrado de datos

#### 3.2.3 Capa de Lógica (`core/logic/`)

**`comparer.py`**
- Clase `Escaner`: Rastrea códigos escaneados
- Mantiene diccionario de códigos y cantidades
- Método `escanear()` para registrar escaneos

**`reporter.py`**
- Función `exportar_resultados_completo()`: Genera reportes Excel
- Crea hojas separadas: Faltantes, Sobrantes, No Encontrados
- Utiliza pandas y openpyxl

#### 3.2.4 Capa de Presentación (`gui/`)

**`main_app.py`**
- Clase `App`: Aplicación principal que extiende `CTk`
- Clase `InventarioTab`: Widget de pestaña para cada inventario
- Manejo de eventos, threads, backup/restauración
- Exportación de reportes con formato Excel

#### 3.2.5 Sistema (`system/`)

**`audit.py`**
- Sistema de logging centralizado (Singleton)
- Archivos rotativos por fecha
- Logger accesible globalmente como `logger`

**`config_manager.py`**
- Gestor de configuración TOML
- Actualmente definido pero no utilizado activamente

#### 3.2.6 Configuración

**`config.toml`**
- Configuración general de la aplicación
- Colores, rutas, parámetros de Excel
- Configuración de reportes y auditoría

### 3.3 Flujo de Dependencias

```
run_app.py
    │
    ├─→ bootstrap.py (configura sys.path)
    │
    └─→ gui/main_app.py
            │
            ├─→ core/data/validator.py
            ├─→ core/logic/comparer.py
            ├─→ core/logic/reporter.py
            ├─→ system/audit.py
            │
            └─→ InventarioTab
                    │
                    ├─→ core/data/models.py
                    └─→ core/logic/comparer.py
```

### 3.4 Patrones de Diseño Utilizados

- **Layered Architecture:** Separación en capas (Data, Logic, GUI, System)
- **Singleton:** Logger en `system/audit.py`
- **Factory:** Carga de inventarios en `validator.py`
- **MVC (parcial):** Separación Model-View-Controller
- **Observer:** Sistema de colas para threads
- **Facade:** Clase `App` como fachada principal

---

## 4. Configuración

### 4.1 Archivo `config.toml`

Ubicado en la raíz del proyecto, contiene toda la configuración:

```toml
[general]
idioma = "es"
theme = "dark"
export_path = "reportes/"
autosave_interval = 120
color_ok = "green"
color_faltante = "red"
color_sobrante = "orange"
color_duplicado = "yellow"

[excel]
extensiones = ["xls", "xlsx"]
columna_codigo = "ARTÍCULO"
columna_cantidad = "CANTIDAD"
columna_descripcion = "DESCRIPCIÓN ARTÍCULO"

[reportes]
formato = "xlsx"
incluir_no_encontrados = true
incluir_resumen = true

[auditoria]
archivo_log = "logs/auditoria.log"
nivel = "INFO"

[comparacion]
tolerancia = 0
incluir_sobrantes = true
```

### 4.2 Variables de Entorno (Opcional)

No se requieren variables de entorno adicionales. Toda la configuración está en `config.toml`.

### 4.3 Personalización

#### Cambiar Tema de la Interfaz

Editar `config.toml`:
```toml
[general]
theme = "light"  # o "dark"
```

#### Cambiar Colores de Visualización

```toml
[general]
color_ok = "green"
color_faltante = "red"
color_sobrante = "orange"
```

#### Configurar Rutas de Exportación

```toml
[general]
export_path = "C:/MisReportes/"
```

---

## 5. Ejecución

### 5.1 Ejecución en Modo Desarrollo

**Desde la línea de comandos:**

```bash
# Windows
python run_app.py

# Linux/macOS
python3 run_app.py
```

**Con entorno virtual activado:**
```bash
# Activar entorno virtual primero
source venv/bin/activate  # Linux/macOS
.\venv\Scripts\activate   # Windows

# Ejecutar
python run_app.py
```

### 5.2 Ejecución del Ejecutable

**Windows:**
```bash
# Navegar al directorio
cd dist/ChekeoCamion

# Ejecutar
ChekeoCamion.exe
```

O hacer doble clic en el archivo `ChekeoCamion.exe`.

### 5.3 Uso Básico de la Aplicación

1. **Abrir Manifiestos Excel:**
   - Clic en "Abrir Manifiestos Excel"
   - Seleccionar uno o más archivos Excel
   - Cada archivo se carga en una pestaña separada

2. **Escanear Códigos:**
   - Ingresar código en el campo de texto
   - Presionar Enter o hacer clic en el botón
   - El código se busca en todos los inventarios abiertos

3. **Exportar Reportes:**
   - "Exportar Inventario Actual": Exporta solo la pestaña activa
   - "Exportar Todos": Exporta todos los inventarios y códigos no encontrados

4. **Gestión Manual:**
   - Botones "+" y "−" para incrementar/decrementar cantidades
   - "Match Todo": Marca todos los artículos del inventario actual como completados

### 5.4 Archivos Generados

**Backup Automático:**
- `backup_inventarios.json`: Se crea/actualiza al cerrar la aplicación
- Contiene estado de todos los inventarios y códigos no encontrados

**Logs:**
- `logs/app_YYYYMMDD.log`: Log diario de la aplicación
- `logs/auditoria.log`: Log de auditoría (si está configurado)

---

## 6. Compilación a Ejecutable

### 6.1 Requisitos para Compilación

```bash
pip install pyinstaller
```

### 6.2 Compilación con PyInstaller

**Usando el archivo spec existente:**
```bash
pyinstaller run_app.spec
```

**Compilación manual:**
```bash
pyinstaller --name=ChekeoCamion \
            --onefile \
            --windowed \
            --icon=icon.ico \
            --add-data "config.toml;." \
            --add-data "core;core" \
            --add-data "gui;gui" \
            --add-data "system;system" \
            run_app.py
```

### 6.3 Resultado de la Compilación

- **Ejecutable:** `dist/ChekeoCamion/ChekeoCamion.exe`
- **Librerías:** `dist/ChekeoCamion/_internal/`
- **Archivos de datos:** Incluidos en `_internal/`

### 6.4 Crear Instalador (Opcional)

Usar herramientas como:
- **Inno Setup** (Windows)
- **NSIS** (Multiplataforma)
- **WiX Toolset** (Windows)

---

## 7. Dependencias

### 7.1 Dependencias Principales

| Paquete | Versión | Propósito |
|---------|---------|-----------|
| `customtkinter` | ≥5.2.0 | Interfaz gráfica moderna |
| `pandas` | ≥2.0.0 | Manejo de datos y Excel |
| `openpyxl` | ≥3.1.0 | Lectura/escritura de archivos Excel |
| `tkinter` | - | Incluido en Python (GUI base) |

### 7.2 Dependencias del Sistema Python

Incluidas en la distribución estándar:
- `dataclasses` (Python 3.7+)
- `typing`
- `os`, `sys`
- `threading`
- `queue`
- `json`
- `logging`
- `datetime`
- `unicodedata`

### 7.3 Crear requirements.txt

```bash
# Generar desde entorno actual
pip freeze > requirements.txt

# O crear manualmente
cat > requirements.txt << EOF
customtkinter>=5.2.0
pandas>=2.0.0
openpyxl>=3.1.0
EOF
```

### 7.4 Instalar Todas las Dependencias

```bash
pip install -r requirements.txt
```

---

## 8. Troubleshooting

### 8.1 Problemas Comunes

#### Error: "No module named 'customtkinter'"

**Solución:**
```bash
pip install customtkinter
```

#### Error: "No module named 'pandas'"

**Solución:**
```bash
pip install pandas
```

#### Error: "Excel file cannot be read"

**Causas posibles:**
- Archivo corrupto
- Formato no soportado (solo .xls y .xlsx)
- Archivo protegido con contraseña

**Solución:**
- Verificar que el archivo no esté corrupto
- Guardar como .xlsx en Excel
- Quitar protección de contraseña

#### Error: "Columnas no encontradas en Excel"

**Causas:**
- Nombres de columnas diferentes a los esperados
- Header en fila diferente

**Solución:**
- Verificar que las columnas se llamen:
  - Código: "ARTÍCULO", "#REGISTRO", "REGISTRO"
  - Descripción: "DESCRIPCIÓN", "DESCRIPCIÓN ARTÍCULO"
  - Cantidad: "CANTIDAD", "EXISTENCIA TEÓRICA"

#### La aplicación se cierra inesperadamente

**Diagnóstico:**
1. Verificar logs en `logs/app_YYYYMMDD.log`
2. Ejecutar desde línea de comandos para ver errores:
   ```bash
   python run_app.py
   ```

**Soluciones comunes:**
- Actualizar dependencias: `pip install --upgrade customtkinter pandas openpyxl`
- Verificar que Python sea 3.8 o superior
- Revisar permisos de escritura en carpeta del proyecto

### 8.2 Problemas de Rendimiento

#### La aplicación va lenta con muchos artículos

**Soluciones:**
- Cerrar otros programas
- Reducir número de inventarios abiertos simultáneamente
- Dividir archivos Excel grandes en múltiples archivos

#### Problemas de memoria

- Cerrar pestañas de inventarios no utilizados
- Reiniciar la aplicación periódicamente

### 8.3 Problemas de Compilación

#### PyInstaller no encuentra módulos

**Solución:**
- Verificar `hiddenimports` en `run_app.spec`
- Agregar módulos faltantes:
  ```python
  hiddenimports=[
      'bootstrap',
      'core.data.models',
      # ... agregar más si es necesario
  ]
  ```

#### El ejecutable no inicia

**Diagnóstico:**
- Ejecutar con consola para ver errores:
  ```python
  console=True  # En run_app.spec
  ```

---

## 9. Anexos

### 9.1 Formato de Archivo Excel Esperado

El archivo Excel debe contener las siguientes columnas (nombres flexibles):

| Columna | Nombres Alternativos | Descripción |
|---------|---------------------|-------------|
| Código | ARTÍCULO, #REGISTRO, REGISTRO | Código único del artículo |
| Descripción | DESCRIPCIÓN, DESCRIPCIÓN ARTÍCULO | Descripción del artículo |
| Cantidad | CANTIDAD, EXISTENCIA TEÓRICA | Cantidad esperada |

**Ejemplo:**
```
ARTÍCULO          | DESCRIPCIÓN ARTÍCULO    | CANTIDAD
123456            | Producto A              | 10
789012            | Producto B              | 5
```

### 9.2 Formato de Backup

El archivo `backup_inventarios.json` tiene la siguiente estructura:

```json
{
  "inventarios": {
    "nombre_archivo.xlsx": [
      {
        "codigo": "123456",
        "descripcion": "Producto A",
        "base": "10",
        "escaneado": "5"
      }
    ]
  },
  "no_encontrados": {
    "999999": 3
  }
}
```

### 9.3 Comandos Útiles

**Verificar versión de Python:**
```bash
python --version
```

**Actualizar pip:**
```bash
python -m pip install --upgrade pip
```

**Listar paquetes instalados:**
```bash
pip list
```

**Limpiar cache de Python:**
```bash
python -m pip cache purge
```

**Eliminar archivos compilados:**
```bash
# Windows
for /r . %d in (__pycache__) do @if exist "%d" rd /s /q "%d"

# Linux/macOS
find . -type d -name __pycache__ -exec rm -r {} +
```

### 9.4 Recursos Adicionales

- **Documentación de Arquitectura:** Ver `ARQUITECTURA.md`
- **Logs:** Revisar `logs/app_YYYYMMDD.log` para diagnóstico
- **Código fuente:** Todos los archivos están comentados y documentados

### 9.5 Contacto y Soporte

Para problemas técnicos:
1. Revisar logs en `logs/`
2. Verificar que todas las dependencias estén instaladas
3. Consultar la documentación de arquitectura
4. Revisar código fuente comentado

---

## Conclusión

Este manual técnico proporciona toda la información necesaria para:
- Instalar el sistema desde cero
- Entender la estructura del código
- Configurar y personalizar la aplicación
- Compilar ejecutables
- Solucionar problemas comunes

Para más detalles sobre la arquitectura del sistema, consultar `ARQUITECTURA.md` o `ARQUITECTURA.pdf`.

---

**Versión del Manual:** 1.0  
**Última Actualización:** 2024  
**Mantenido por:** Equipo de Desarrollo Chekeo Camion


