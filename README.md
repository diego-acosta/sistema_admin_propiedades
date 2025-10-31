# Inmobiliaria Desktop (Tkinter + SQLite)

Aplicación de escritorio en Python usando Tkinter y SQLite con arquitectura por capas (MVC ligero). Navegación entre pantallas mediante un FrameManager con stack para preservar estado.

## Requisitos

- Python 3.11+
- `pip` para instalar dependencias

## Pasos para correr

1. Crear el entorno virtual

```
python -m venv .venv
```

2. Activar el entorno virtual

- Windows (PowerShell):
```
.venv\\Scripts\\Activate.ps1
```
- macOS/Linux:
```
source .venv/bin/activate
```

3. Instalar dependencias

```
pip install -r requirements.txt
```

4. Inicializar la base de datos

```
python -m config.db_init
```

5. Ejecutar la app

```
python run.py
```

Usuario inicial: `admin` / `admin123`.

## Estructura de carpetas

```
./
├─ README.md
├─ requirements.txt
├─ .gitignore
├─ run.py
├─ config/
│  ├─ __init__.py
│  ├─ settings.py
│  └─ db_init.py
├─ core/
│  ├─ __init__.py
│  ├─ app.py
│  └─ frame_manager.py
├─ entidades/
│  ├─ __init__.py
│  ├─ user.py
│  └─ cliente.py
├─ repositorios/
│  ├─ __init__.py
│  ├─ base_repository.py
│  ├─ user_repository.py
│  └─ cliente_repository.py
├─ servicios/
│  ├─ __init__.py
│  ├─ auth_service.py
│  ├─ user_service.py
│  └─ cliente_service.py
└─ view/
   ├─ __init__.py
   ├─ assets/
   ├─ components/
   │  └─ toolbar.py
   ├─ login_frame.py
   ├─ dashboard_frame.py
   ├─ users_frame.py
   └─ clients_frame.py
```

## FrameManager y navegación

La aplicación usa un `FrameManager` con una pila (stack):
- `register(name, frame_cls)`: registra la clase del Frame.
- `push(name, **kwargs)`: oculta el frame actual, muestra (o crea) el nuevo y lo apila.
- `pop()`: oculta el actual y muestra el anterior preservando su estado.
- `show(name, **kwargs)`: salta directo a un frame registrado.

Todos los formularios son `tk.Frame` dentro de una sola raíz `tk.Tk`. No se destruyen al navegar; se ocultan con `pack_forget()` y se muestran con `pack(fill='both', expand=True)`, preservando widgets y contenido.

## Agregar nuevos Frames

1. Crear un `Frame` en `view/` que herede de `tk.Frame`.
2. Registrar en `core/app.py` con `frame_manager.register("NombreFrame", ClaseFrame)`.
3. Navegar con `frame_manager.push("NombreFrame", **kwargs)`.

Opcionalmente, implementar `on_show(**kwargs)` en el Frame para recibir parámetros al mostrarse.

## Notas de seguridad

- Contraseñas hasheadas con bcrypt (salt incluido por la librería).
- No commitear secretos ni `.env`. No commitear la base de datos de producción.

