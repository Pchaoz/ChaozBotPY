# 🤖 KaosBot

> Bot multifunción para Discord desarrollado en Python con `discord.py` y persistencia de datos en **Supabase**.

---

## ✨ Funcionalidades

- 🎂 **Gestión de cumpleaños** — Registra, elimina y consulta cumpleaños. Aviso automático diario.
- 🚫 **Filtro de GIFs** — Blacklist de GIFs que se eliminan automáticamente en canales configurados.
- 🛠️ **Herramientas de administración** — Ban/unban por ID, gestión de slash commands.
- ⚡ **Slash commands** — Todos los comandos principales disponibles también como `/comando`.

---

## 🛠️ Tecnologías

| Tecnología | Uso |
|---|---|
| Python 3.10+ | Lenguaje principal |
| [discord.py](https://discordpy.readthedocs.io/) | API de Discord |
| [Supabase](https://supabase.com/) | Base de datos (PostgreSQL) |
| [python-decouple](https://pypi.org/project/python-decouple/) | Variables de entorno |

---

## 🚀 Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/Pchaoz/ChaozBotPY.git
cd ChaozBotPY
```

### 2. Instalar dependencias

El proyecto incluye un `requirements.txt` con las versiones exactas:

```bash
pip install -r requirements.txt
```

```
discord.py==2.4.0
python-decouple==3.8
supabase==2.13.0
tzdata==2025.1
```

### 3. Configurar variables de entorno

Crea un archivo `.env` en la raíz del proyecto:

```env
DISCORD_TOKEN=tu_token_aqui
DATABASE_URL=https://xxxx.supabase.co
DATABASE_KEY=tu_api_key_aqui
OWNER_ID=tu_id_de_discord
TIMEZONE=Europe/Madrid
BOTAVATAR=https://url-del-avatar-del-bot.gif
MYDISCORDAVATAR=https://url-de-tu-avatar.gif
```

### 4. Configurar Supabase

Crea las siguientes tablas en tu proyecto de Supabase:

**`birthdays`**
```sql
create table birthdays (
  id bigint primary key generated always as identity,
  name text not null,
  date text not null
);
```

**`gif_blacklist`**
```sql
create table gif_blacklist (
  id bigint primary key generated always as identity,
  gif_value text not null
);
```

**`table_updates`**
```sql
create table table_updates (
  id bigint primary key,
  last_update text
);
-- Inserta el registro inicial
insert into table_updates (id, last_update) values (1, 'N/A');
```

### 5. Ejecutar el bot

Con Docker:

```bash
docker compose up -d --build
```

O directamente:

```bash
python src/main.py
```

---

## 📋 Comandos

### 🎂 Cumpleaños

| Comando | Slash | Descripción |
|---|---|---|
| `>addCumple <nombre> <fecha>` | `/addcumple` | Añade un cumpleaños. Fecha en formato `DD-MM-AAAA` |
| `>deleteCumple <nombre>` | `/deletecumple` | Elimina el cumpleaños de una persona |
| `>listCumples` | `/listcumples` | Lista todos los cumpleaños registrados |
| `>cumplesHoy` | `/cumpleshoy` | Muestra si hoy hay cumpleaños o cuándo es el próximo |

### 🚫 Filtro de GIFs *(solo admins)*

| Comando | Slash | Descripción |
|---|---|---|
| `>filtrargif <gif>` | `/filtrargif` | Añade un GIF a la lista negra (nombre o enlace) |
| `>quitargif <gif>` | `/quitargif` | Elimina un GIF de la lista negra |
| `>listargifs` | `/listargifs` | Muestra todos los GIFs bloqueados |

### ⚙️ Configuración del servidor *(solo admins)*

| Slash | Descripción |
|---|---|
| `/config ver` | Muestra la configuración actual |
| `/config cumples [canal]` | Canal de avisos de cumpleaños. Sin canal, los desactiva |
| `/config novedades [canal]` | Canal donde el bot avisa de sus actualizaciones. Sin canal, los desactiva |
| `/config gifs_activar <canal>` | Activa el filtro de GIFs en un canal |
| `/config gifs_desactivar <canal>` | Desactiva el filtro en un canal |

### 🛠️ Administración *(solo Owner)*

| Comando | Descripción |
|---|---|
| `>banporid <id> [motivo]` | Banea un usuario por su ID |
| `>unbanporid <id>` | Desbanea un usuario por su ID |
| `>resetSlash` | Vuelve a sincronizar los slash commands y borra duplicados del servidor |
| `>reiniciarCumples` | Reinicia la tarea periódica de cumpleaños |

### 🤖 Generales

| Comando | Slash | Descripción |
|---|---|---|
| `>hola` | `/hola` | El bot te saluda |
| `>info` | `/info` | Muestra la lista de comandos |

---

## ⚙️ Configuración de Canales

Cada servidor elige sus canales con `/config`. Se guardan en `data/guilds.db` (SQLite), así que esa carpeta debe conservarse: `compose.yaml` ya la monta como volumen. Un servidor sin configurar no recibe avisos ni filtra GIFs.

Si el `.env` todavía tiene `GIF_FILTER_CHANNELS` y `BIRTHDAY_CHANNEL_ID`, se importan una sola vez al servidor al que pertenecen esos canales (el de cumpleaños se usa también para las novedades). Después se pueden borrar.

> ⚠️ Los cumpleaños y la blacklist de GIFs siguen siendo **comunes a todos los servidores**; lo que es propio de cada uno son los canales.

---

## 🚀 Publicar una versión

Cambia `VERSION` en `src/version.py` y vuelve a desplegar. Al arrancar, el bot lo anuncia una sola vez en cada servidor que tenga canal de novedades. La versión actual aparece en `/info`.

---

## 🔐 Permisos

| Nivel | Acceso |
|---|---|
| **Owner** | Todos los comandos sin restricción |
| **Administrador del servidor** | `/config` y comandos de gestión de GIFs |
| **Usuario general** | Comandos de cumpleaños, hola e info |

---

## 🔄 Tareas Automáticas

| Tarea | Frecuencia | Descripción |
|---|---|---|
| `update_database` | Cada 5 horas | Actualiza el registro de última actualización en Supabase |
| `check_birthdays` | Diaria a las 00:00 | Comprueba y anuncia cumpleaños del día |

---

## 📁 Estructura del Proyecto

```
.
├── src/
│   ├── main.py          # Arranque del bot y gestión de errores
│   ├── settings.py      # Variables del .env
│   ├── version.py       # Versión actual del bot
│   ├── database.py      # Acceso a Supabase (cumpleaños y blacklist)
│   ├── guild_config.py  # Configuración por servidor (SQLite)
│   ├── utils.py
│   └── cogs/            # Comandos: general, birthdays, gifs, config, admin
├── data/                # guilds.db (se crea solo, no subir a git)
├── Dockerfile
├── compose.yaml
├── .gitignore
├── ChaozBotPY.code-workspace
├── requirements.txt     # Dependencias con versiones fijas
├── .env                 # Variables de entorno (no subir a git)
└── README.md
```

---

## 📝 Notas

- La caché de GIFs se carga al iniciar el bot. Los cambios hechos directamente en Supabase sin usar los comandos requieren reinicio.
- Los slash commands pueden tardar hasta **1 hora** en propagarse globalmente tras sincronizarse.
- Si `tzdata` no está disponible en el sistema, el bot usa la zona horaria local como fallback.

---

## 👤 Autor

**Pchaozz** — [Discord](https://discord.com/)

---

## 📄 Licencia

Este proyecto es de uso privado. Contacta al autor para más información.
