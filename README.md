# Windows Optimizer 2.0

Aplicación Python con interfaz gráfica para Windows 10 y 11 x64. Conserva el script PowerShell original.

## Descargar el EXE

1. Abre [Actions](https://github.com/AbenamarCanseco/Optimizaci-n-/actions).
2. Selecciona el flujo **Compilar Windows Optimizer** y la ejecución exitosa más reciente de la rama **python-exe**.
3. En Artifacts descarga **WindowsOptimizer-x64** (requiere iniciar sesión en GitHub).
4. Extrae el ZIP y abre **WindowsOptimizer.exe**. Acepta la solicitud de administrador si confías en el archivo y revisaste el código.

No se necesita Python instalado para usar el EXE. El binario no está firmado digitalmente.

## Funciones
Limpieza de temporales antiguos, DISM, SFC, limpieza de componentes, optimización de almacenamiento según el tipo de unidad y listado de programas de inicio. Las tareas se pueden seleccionar y muestran un registro de resultados. No se desactiva Defender ni Windows Update.

Guarda tus documentos y haz una copia de seguridad antes de realizar mantenimiento. No garantiza mejoras de rendimiento. La compilación comprueba la sintaxis, pero no prueba las operaciones de mantenimiento en una PC real.

## Compilar localmente (opcional)

Con Python 3.12 x64 instalado:

```powershell
python -m pip install pyinstaller==6.11.1
python -m PyInstaller --noconfirm --clean --onefile --windowed --uac-admin --name WindowsOptimizer WindowsOptimizer.py
```

El ejecutable se genera en dist/WindowsOptimizer.exe.
