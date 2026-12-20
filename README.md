

\# Sistema Web de Gestión de Inventario y Ventas



\## Grupo 3 | UAPA



\## Descripción del proyecto



Sistema web de gestión de inventario y ventas desarrollado como proyecto final de la asignatura Software Libre de la Universidad Abierta para Adultos (UAPA).



El sistema tiene como propósito facilitar la administración de productos, el control de existencias, el registro de ventas, la consulta de usuarios y la generación de reportes mediante una interfaz web intuitiva.



El proyecto integra tecnologías de software libre, programación backend, bases de datos relacionales y una arquitectura de tres capas.



\## Objetivo general



Desarrollar un sistema web funcional que permita gestionar productos, controlar el inventario y registrar operaciones de venta, garantizando la integridad de la información mediante una base de datos relacional.



\## Funcionalidades principales



\### Autenticación

\- Inicio y cierre de sesión.

\- Validación de credenciales.

\- Almacenamiento de contraseñas mediante hash.

\- Identificación de usuarios y sus roles.



\### Panel principal

\- Resumen general del sistema.

\- Cantidad de productos registrados.

\- Cantidad de usuarios activos.

\- Total de ventas realizadas.

\- Ingresos generados.

\- Control de existencias.



\### Gestión de productos

\- Registro de nuevos productos.

\- Consulta y búsqueda de productos.

\- Actualización de información.

\- Eliminación de productos según las restricciones de integridad.

\- Control de precios y existencias.

\- Identificación mediante códigos de barras.



\### Gestión de ventas

\- Registro de ventas.

\- Selección de productos y cantidades.

\- Cálculo de importes.

\- Actualización automática del inventario.

\- Consulta del historial de ventas.

\- Visualización del detalle de las transacciones.



\### Gestión de usuarios

\- Consulta de usuarios activos.

\- Identificación de roles.

\- Autenticación mediante PostgreSQL.



\### Reportes

\- Indicadores generales del negocio.

\- Gráficos de ingresos mensuales.

\- Gráficos de productos vendidos.

\- Identificación de productos con existencias bajas.

\- Visualización dinámica mediante Chart.js.



\## Tecnologías utilizadas



| Tecnología | Aplicación |

|---|---|

| Python | Lenguaje de programación backend |

| Django | Framework de desarrollo web |

| PostgreSQL | Sistema gestor de bases de datos |

| HTML5 | Estructura de interfaces |

| CSS3 | Diseño y presentación visual |

| JavaScript | Interactividad |

| Chart.js | Visualización de datos y gráficos |

| Psycopg | Conexión entre Python y PostgreSQL |

| pgcrypto | Hash y validación de contraseñas |

| Git | Control de versiones |

| GitHub | Alojamiento del código fuente |

| pgAdmin | Administración de PostgreSQL |

| Visual Studio Code | Entorno de desarrollo |



\## Arquitectura del sistema



El proyecto se organiza siguiendo una arquitectura de tres capas.



```mermaid

flowchart TD

&#x20;   A\["Capa de presentación: HTML, CSS, JavaScript y Chart.js"]

&#x20;   B\["Capa de lógica de negocio: Python y Django"]

&#x20;   C\["Capa de acceso a datos: ORM y Psycopg"]

&#x20;   D\[("PostgreSQL")]

&#x20;   A --> B

&#x20;   B --> C

&#x20;   C --> D

```



\### Capa de presentación



Responsable de la interfaz gráfica y de la interacción entre el usuario y el sistema.



\### Capa de lógica de negocio



Gestiona las solicitudes, validaciones, operaciones y procesos necesarios para el funcionamiento de los módulos.



\### Capa de acceso a datos



Gestiona la comunicación con PostgreSQL mediante el ORM de Django, Psycopg, funciones y procedimientos almacenados.



\## Base de datos



La base de datos utiliza un modelo relacional compuesto por cuatro tablas principales:



\- usuario

\- producto

\- venta

\- detalle\_venta



```mermaid

erDiagram

&#x20;   USUARIO ||--o{ PRODUCTO : registra

&#x20;   USUARIO ||--o{ VENTA : realiza

&#x20;   VENTA ||--o{ DETALLE\_VENTA : contiene

&#x20;   PRODUCTO ||--o{ DETALLE\_VENTA : incluye

```



\### Procedimientos almacenados principales



\- sp\_login\_usuario

\- sp\_registrar\_venta

\- sp\_listar\_productos

\- sp\_productos\_mas\_vendidos



\### Funciones principales



\- fn\_autenticar\_usuario

\- fn\_insertar\_usuario

\- fn\_insertar\_producto

\- fn\_listar\_productos

\- sp\_ver\_historial



La base de datos incorpora claves primarias, claves foráneas, restricciones de integridad y mecanismos de autenticación mediante pgcrypto.



\## Integrantes del equipo



| Integrante | Rol y responsabilidad |

|---|---|

| Ángel | Administrador y Product Owner |

| Joel | Desarrollador Backend y Base de Datos |

| Jorge | Analista de Requerimientos |

| Ermis | Arquitecta de Software de Tres Capas |

| Esmerlin | Desarrolladora del Módulo de Productos |

| Jesús | Desarrollador de Ventas y Stock |

| Wandely | Desarrolladora del Módulo de Reportes |

| Andreina | QA y Documentación |



\## Estructura del proyecto



```text

Grupo\_Tecnologico\_3/

│

├── database/

│   └── grupo\_proyecto\_web.sql

│

├── inventario/

│   ├── migrations/

│   ├── templates/

│   ├── models.py

│   ├── views.py

│   └── urls.py

│

├── sistema/

│   ├── settings.py

│   ├── urls.py

│   ├── asgi.py

│   └── wsgi.py

│

├── .env.example

├── .gitignore

├── manage.py

├── requirements.txt

└── README.md

```



\## Requisitos de instalación



\- Python 3.12

\- PostgreSQL

\- Git

\- Navegador web

\- pgAdmin (opcional)



\## Instalación y configuración



\### 1. Clonar el repositorio



```bash

git clone https://github.com/ManuuScript/Grupo\_Tecnologico\_3.git

cd Grupo\_Tecnologico\_3

```



\### 2. Crear un entorno virtual



```bash

python -m venv venv

```



Activar el entorno virtual en Windows:



```cmd

venv\\Scripts\\activate

```



En Linux o macOS:



```bash

source venv/bin/activate

```



\### 3. Instalar las dependencias



```bash

pip install -r requirements.txt

```



\### 4. Configurar PostgreSQL



Crear una base de datos vacía con el nombre:



```text

grupo\_proyecto\_web

```



Importar el archivo:



```text

database/grupo\_proyecto\_web.sql

```



Este archivo contiene la estructura de las tablas, funciones, procedimientos almacenados y relaciones necesarias para el sistema.



\### 5. Configurar las variables de entorno



Crear un archivo llamado `.env` tomando como referencia `.env.example`.



```env

DB\_NAME=grupo\_proyecto\_web

DB\_USER=postgres

DB\_PASSWORD=your\_password

DB\_HOST=localhost

DB\_PORT=5432

SECRET\_KEY=your\_secret\_key

DEBUG=True

```



Sustituir los valores de ejemplo por los correspondientes a la instalación local.



Para generar una clave secreta de Django:



```bash

python -c "from django.core.management.utils import get\_random\_secret\_key; print(get\_random\_secret\_key())"

```



El archivo `.env` no debe publicarse en GitHub.



\### 6. Preparar la base de datos



El respaldo SQL incluye las tablas internas de Django.



La sincronización del historial de migraciones y la creación del usuario inicial deben realizarse antes de utilizar el sistema.



\### 7. Ejecutar el servidor



```bash

python manage.py runserver

```



Abrir en el navegador:



http://127.0.0.1:8000/



\## Seguridad



El proyecto incorpora los siguientes mecanismos:



\- Variables de entorno para credenciales.

\- Almacenamiento de contraseñas mediante hash.

\- Autenticación de usuarios.

\- Gestión de sesiones.

\- Restricciones de integridad referencial.

\- Exclusión de archivos privados mediante .gitignore.



El sistema está orientado a fines académicos y demostrativos. Para su implementación en producción se requieren configuraciones y verificaciones adicionales de seguridad.



\## Video demostrativo



El proyecto cuenta con un video demostrativo en el que se presenta el funcionamiento de los diferentes módulos del sistema en tiempo real.



\## Estado del proyecto



Proyecto funcional en entorno de desarrollo local, elaborado con fines académicos.



\## Institución académica



Universidad Abierta para Adultos (UAPA)



Asignatura: Desarrollo de Proyectos con Software



Equipo: Grupo 3



Año: 2026



\---



Desarrollado colaborativamente por los integrantes del Grupo Tecnológico 3.



