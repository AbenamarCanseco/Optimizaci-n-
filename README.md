# Windows Optimizer v1.0

Script PowerShell de mantenimiento para Windows 10 y Windows 11.

## Funciones

- Limpieza de archivos temporales con más de siete días de antigüedad.
- Reparación de la imagen de Windows mediante DISM.
- Comprobación de archivos del sistema con SFC.
- Limpieza del almacén de componentes.
- Optimización del almacenamiento según el tipo de unidad.
- Listado de aplicaciones de inicio, sin desactivarlas.

## Uso

Descarga `Optimizar-Windows.ps1` desde este repositorio. Revisa su contenido. Guarda tu trabajo y realiza una copia de seguridad de tus archivos importantes. Abre PowerShell como administrador y ejecuta estos comandos desde la carpeta donde guardaste el archivo:

```powershell
Unblock-File -Path .\Optimizar-Windows.ps1
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\Optimizar-Windows.ps1
```

No se cambia permanentemente la política de ejecución. Si una política de la organización impide ejecutar el archivo, consulta al administrador.

Revisa los avisos al terminar y reinicia el equipo si corresponde. DISM puede requerir conexión a Internet. El script no desactiva Defender ni Windows Update, ni elimina cuentas de usuario. No garantiza mejoras de velocidad. No se ha probado en un equipo Windows real.
