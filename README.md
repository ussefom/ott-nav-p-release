# OTT Navigator patched releases

Este repositorio público contiene únicamente los APK publicados y el canal de
actualización [`stable.json`](stable.json). El código y las claves de firma se
conservan fuera de este repositorio.

URL estable: `https://raw.githubusercontent.com/ussefom/ott-nav-p-release/main/stable.json`

La identidad nueva `io.github.ussefom.ottnavpatched` tendrá su propio feed en
`stable-fork.json` una vez que su primera APK pase las pruebas y se publique una
Release con un tag `v<version>-fork.<n>`. El feed anterior no se sustituye.

## Publicar una versión siguiente

1. Construir y probar el APK en el repositorio privado. Firmarlo con el mismo
   certificado local y asignar un `versionCode` mayor que el publicado.
2. Crear una GitHub Release con un tag nuevo y adjuntar el APK con el nombre
   exacto `latest-patched.apk`.
3. El workflow verifica paquete, firma y versión, calcula el SHA-256 y actualiza
   `stable.json`. Si falla, el canal permanece apuntando a la versión anterior.

El primer APK con actualizador incorporado debe instalarse manualmente.
