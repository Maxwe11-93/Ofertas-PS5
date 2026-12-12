# Ofertas PS5 Nicaragua

App web (no oficial) que muestra los juegos de PS5 en oferta en la PlayStation Store de Nicaragua, con precios en córdobas.

- **Se actualiza sola** todos los días a las 11:43 a.m. (hora de Nicaragua) con GitHub Actions (`.github/workflows/actualizar.yml`).
- **Instalar en iPhone:** abre la app en Safari → botón Compartir → *Agregar a pantalla de inicio*.
- **Avisos al celular:** instala la app gratuita **ntfy** (App Store), toca **+** y suscríbete al tema `ofertas-ps5-ni-5fca157a`. Te llega una notificación cuando aparecen ofertas nuevas.
- **Probar a mano:** pestaña *Actions* → *Actualizar ofertas PS5* → *Run workflow*.

Archivos: `updater.py` descarga las ofertas y escribe `data.json`; `index.html` es la app.
