# Chekeo Camion - Sistema de Gestión de Inventarios

Sistema de gestión de inventarios con interfaz gráfica moderna desarrollado en Python usando CustomTkinter. Permite escanear códigos de artículos, comparar con inventarios base y generar reportes en Excel.

## 🚀 Características

- **Interfaz gráfica moderna** con CustomTkinter
- **Escaneo de códigos en tiempo real** con actualización automática
- **Múltiples inventarios** gestionados mediante pestañas
- **Exportación a Excel** con reportes de faltantes, sobrantes y no encontrados
- **Sistema de backup automático** para recuperar sesiones
- **Detección automática de columnas** en archivos Excel
- **Normalización inteligente** de códigos de artículos

## 📋 Requisitos

- Python 3.8 o superior
- Windows, Linux o macOS

## 🔧 Instalación

1. Clona el repositorio:
```bash
git clone https://github.com/tu-usuario/inventory_app.git
cd inventory_app
```

2. Instala las dependencias:
```bash
pip install -r requirements.txt
```

## ▶️ Uso

Ejecuta la aplicación:
```bash
python run_app.py
```

### Funcionalidades principales:

1. **Cargar inventarios**: Haz clic en "Abrir Manifiestos Excel" y selecciona uno o más archivos Excel
2. **Escanear códigos**: Ingresa códigos en el campo de texto y presiona Enter
3. **Exportar reportes**: Usa "Exportar Inventario Actual" o "Exportar Todos" para generar reportes Excel
4. **Match Todo**: Marca todos los artículos como completos en el inventario actual

## 📁 Estructura del Proyecto

```
inventory_app/
├── core/               # Lógica de negocio
│   ├── data/          # Modelos y validación
│   └── logic/         # Comparación y reportes
├── gui/               # Interfaz gráfica
├── system/            # Sistema de logging
├── tests/             # Pruebas unitarias
├── logs/              # Archivos de log
├── run_app.py         # Punto de entrada
└── requirements.txt   # Dependencias
```

## 🛠️ Desarrollo

### Compilar a ejecutable

Para crear un ejecutable con PyInstaller:

```bash
pyinstaller run_app.spec
```

El ejecutable se generará en la carpeta `dist/`.

## 📚 Documentación

Consulta el [Manual Técnico](MANUAL_TECNICO.md) para información detallada sobre:
- Arquitectura del sistema
- Estructura de código
- Configuración avanzada
- Troubleshooting

## 🧪 Pruebas

Ejecuta las pruebas unitarias:

```bash
python -m pytest tests/
```

## 📝 Licencia

Este proyecto es de uso privado.

## 👤 Autor

Desarrollado para gestión de inventarios de camiones.

---

**Nota**: Asegúrate de tener los permisos necesarios para leer/escribir archivos Excel y crear archivos de log en el directorio del proyecto.

