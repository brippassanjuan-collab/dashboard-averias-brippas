# 💧 Dashboard de Averías BRIPPAS San Juan

Dashboard interactivo para el seguimiento y análisis de reportes de averías del sistema BRIPPAS San Juan - Fugas + Agua Para el Pueblo.

![Optimizado para móviles](https://img.shields.io/badge/Mobile-Optimized-green)
![Python](https://img.shields.io/badge/Python-3.11+-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.31.0-red)

## 🌟 Características

- 📊 **KPIs en tiempo real**: Total de averías, familias beneficiadas, población y metros de tubería
- 📈 **Visualizaciones interactivas**: Gráficos de barras, tortas y análisis por eje territorial
- 🔍 **Filtros dinámicos**: Por fecha, eje territorial y estatus
- 📱 **Responsive**: Optimizado para móviles, tablets y escritorio
- 🔄 **Actualización automática**: Conectado directamente a Google Sheets
- 🎨 **Interfaz moderna**: Diseño limpio y profesional

## 🖼️ Vista Previa

### Escritorio
![Dashboard en escritorio](https://via.placeholder.com/800x400?text=Dashboard+Escritorio)

### Móvil
![Dashboard en móvil](https://via.placeholder.com/400x800?text=Dashboard+M%C3%B3vil)

## 🚀 Demo en Vivo

🔗 [Ver Dashboard en Vivo](https://tu-app.streamlit.app)

## 📋 Datos Visualizados

El dashboard muestra:

- **Total de averías atendidas**
- **Familias y población beneficiada**
- **Metros de tubería reparada**
- **Estatus de averías** (Ejecutada / En Ejecución)
- **Tipo de avería** (Agua Potable / Aguas Servidas)
- **Distribución por eje territorial** (EJE 1-7)
- **Códigos de reporte** (VENAPP / X50 / 0800)

## 🛠️ Tecnologías

- **Streamlit**: Framework de Python para aplicaciones web
- **Plotly**: Gráficos interactivos
- **Pandas**: Análisis y manipulación de datos
- **Google Sheets API**: Conexión con fuente de datos
- **Python 3.11+**

## 📦 Instalación Local

### Requisitos previos

- Python 3.11 o superior
- Cuenta de Google Cloud con API habilitadas
- Credenciales de servicio de Google

### Pasos de instalación

1. **Clonar el repositorio**
   ```bash
   git clone https://github.com/TU_USUARIO/dashboard-averias-brippas.git
   cd dashboard-averias-brippas
   ```

2. **Crear entorno virtual**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Mac/Linux
   source venv/bin/activate
   ```

3. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar credenciales**
   
   Crear archivo `.streamlit/secrets.toml`:
   ```toml
   sheet_url = "TU_URL_DE_GOOGLE_SHEETS"
   
   [gcp_service_account]
   type = "service_account"
   project_id = "tu-project-id"
   private_key_id = "tu-key-id"
   private_key = "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n"
   client_email = "tu-service-account@proyecto.iam.gserviceaccount.com"
   client_id = "123456789"
   auth_uri = "https://accounts.google.com/o/oauth2/auth"
   token_uri = "https://oauth2.googleapis.com/token"
   auth_provider_x509_cert_url = "https://www.googleapis.com/oauth2/v1/certs"
   client_x509_cert_url = "https://..."
   ```

5. **Ejecutar aplicación**
   ```bash
   streamlit run dashboard_averias.py
   ```

6. **Abrir en navegador**
   
   La aplicación se abrirá automáticamente en `http://localhost:8501`

## 🌐 Despliegue en Streamlit Cloud

1. Sube tu código a GitHub
2. Ve a [Streamlit Cloud](https://streamlit.io/cloud)
3. Conecta tu repositorio
4. Configura los secrets en la configuración de la app
5. ¡Despliega!

Ver la [guía completa](GUIA_COMPLETA.md) para instrucciones detalladas.

## 📱 Optimización Móvil

El dashboard está optimizado para dispositivos móviles con:

- ✅ Diseño responsive que se adapta a cualquier pantalla
- ✅ Sidebar colapsada por defecto en móvil
- ✅ Gráficos táctiles con zoom y pan
- ✅ Fuentes y elementos escalables
- ✅ KPIs apilados en pantallas pequeñas
- ✅ Carga rápida en conexiones lentas

## 🔄 Actualización de Datos

Los datos se actualizan automáticamente desde Google Sheets:

- Cache de 5 minutos por defecto
- Botón manual de actualización disponible
- Sincronización en tiempo real con el formulario de Google

## 🎨 Personalización

### Cambiar colores

Edita en `dashboard_averias.py`:

```python
color_discrete_map={
    'EJECUTADA': '#10b981',      # Verde
    'EN EJECUCION': '#f59e0b'    # Naranja
}
```

### Agregar nuevos gráficos

```python
def nuevo_grafico(df):
    fig = px.bar(
        df,
        x='columna_x',
        y='columna_y',
        title="Título del Gráfico"
    )
    return fig
```

### Modificar KPIs

En la función `mostrar_kpis()`, agrega nuevas métricas según tus necesidades.

## 📊 Estructura de Datos Esperada

El Google Sheet debe contener las siguientes columnas:

| Columna | Tipo | Descripción |
|---------|------|-------------|
| FECHA DE ATENCION | Fecha | Fecha de atención de la avería |
| ESTATUS DE LA AVERÍA | Texto | EJECUTADA / EN EJECUCION |
| TPO DE AVERIA | Texto | AGUA POATBLE / AGUAS SERVIDAS |
| EJE TERRITORIAL | Texto | EJE 1, EJE 2, ..., EJE 7 |
| CODIGO (VENAPP/0800/X50) | Texto | Código del reporte |
| FAMILIAS BENEFICIADAS | Número | Cantidad de familias |
| POBLACIÓN BENEFICIADA | Número | Cantidad de personas |
| METROS DE TUBERÍA | Número | Metros reparados |

## 🔒 Seguridad

- ❌ **NO** incluyas credenciales en el repositorio
- ✅ Usa secrets de Streamlit Cloud o variables de entorno
- ✅ Comparte el Google Sheet solo con la cuenta de servicio
- ✅ Mantén actualizado el archivo `.gitignore`

## 🐛 Solución de Problemas

### Error de conexión a Google Sheets

1. Verifica que compartiste la hoja con el `client_email`
2. Confirma que las APIs están habilitadas
3. Revisa el formato del `private_key` (debe incluir `\n`)

### Columnas no encontradas

1. Verifica los nombres exactos en tu Google Sheet
2. Ajusta los nombres en el código si son diferentes

### Dashboard lento

1. Reduce el cache TTL
2. Filtra datos innecesarios
3. Optimiza las consultas a Google Sheets

Ver la [guía completa](GUIA_COMPLETA.md) para más soluciones.

## 📝 Licencia

Este proyecto es de código abierto y está disponible bajo la licencia MIT.

## 👥 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📧 Contacto

Para preguntas o sugerencias, por favor abre un issue en GitHub.

## 🙏 Agradecimientos

- Equipo BRIPPAS San Juan
- Comunidad de Streamlit
- Todos los contribuidores

---

**Hecho con ❤️ para mejorar el servicio de agua potable en San Juan**
