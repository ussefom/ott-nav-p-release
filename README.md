# OTT Navigator patched releases

Este repositorio público contiene únicamente los APK publicados y el canal de
actualización [`stable.json`](stable.json). El código y las claves de firma se
conservan fuera de este repositorio.

URL estable: `https://raw.githubusercontent.com/ussefom/ott-nav-p-release/main/stable.json`

El canal `stable-fork.json` sirve actualmente al paquete `ott.nav.p1771`
(`1.7.7.1-p1` en adelante). El paquete histórico
`io.github.ussefom.ottnavpatched` (fork p7) sigue disponible en sus Releases,
pero no se actualiza a través de este feed: la instalación de la nueva identidad
es manual. Una Release de prueba con `versionName` terminado en `-test` puede
ser reemplazada por la release final aunque tenga un `versionCode` menor; para
el resto de releases el `versionCode` debe avanzar.

## Publicar una versión siguiente

1. Construir y probar el APK en el repositorio privado. Firmarlo con el mismo
   certificado local y asignar un `versionCode` mayor que el publicado.
2. Crear una GitHub Release con un tag nuevo y adjuntar el APK con el nombre
   exacto `latest-patched.apk`.
3. El workflow verifica paquete, firma y versión, calcula el SHA-256 y actualiza
   `stable.json`. Si falla, el canal permanece apuntando a la versión anterior.

El primer APK con actualizador incorporado debe instalarse manualmente.
