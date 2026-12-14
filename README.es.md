<p align="center">
  <img src="assets/banner.svg" alt="android-agent-skills banner" width="100%" />
</p>

<p align="center">
  <a href="README.md">English</a> | <b>Español</b>
</p>

---

**Evita que los agentes de programación con IA generen archivos Gradle rotos, APKs pesados de 25 MB y errores de permisos en Android 13–15.**

`android-agent-skills` es una colección práctica de **Skills para Agentes de IA** + una **CLI en Python sin dependencias** que se instala en **Codex**, **Claude Code**, **Cursor** y **Gemini CLI**, y además audita cualquier proyecto Android localmente en segundos.

## Instalación rápida (1 comando)

```bash
git clone https://github.com/wiss02/android-agent-skills.git
cd android-agent-skills

# Instalar en todos los agentes compatibles (Codex, Claude Code, Cursor, Gemini CLI)
./install.sh all /ruta/a/tu-proyecto-android
```

O elegir un agente específico:

```bash
python3 cli/android_skills.py install --agent codex  --target /ruta/al/proyecto
python3 cli/android_skills.py install --agent claude --target /ruta/al/proyecto
python3 cli/android_skills.py install --agent cursor --target /ruta/al/proyecto
python3 cli/android_skills.py install --agent gemini --target /ruta/al/proyecto
```

## Skills incluidos

1. **[`android-compose-starter`](skills/android-compose-starter/SKILL.md):** Plantilla moderna de Kotlin 2.0 + AGP 8.7 + Jetpack Compose Material 3 que compila al primer intento.
2. **[`android-low-ram-optimizer`](skills/android-low-ram-optimizer/SKILL.md):** Optimización de APK ligero y bajo consumo de RAM/batería para celulares de 2–4 GB de RAM.
3. **[`android-github-actions-apk`](skills/android-github-actions-apk/SKILL.md):** Compilación de APKs en la nube con GitHub Actions sin PC, artefactos y Releases automáticos.
4. **[`android-notifications-and-services`](skills/android-notifications-and-services/SKILL.md):** Implementación segura de `NotificationListenerService` + `RemoteInput` con protección anti-bucles y guía de *Ajustes restringidos* en Android 13–15.
5. **[`android-security-audit`](skills/android-security-audit/SKILL.md):** Auditoría de seguridad previa a publicar APK (secretos expuestos, tráfico HTTP sin cifrar, componentes exportados).
6. **[`android-compose-testing-ci`](skills/android-compose-testing-ci/SKILL.md):** Tests unitarios JVM rápidos y Android Lint en CI sin depender de emuladores lentos.

## Auditor estático integrado (Gratis y sin API Key)

```bash
python3 cli/android_skills.py audit /ruta/a/tu-proyecto-android
```

Detecta al instante claves API filtradas en el código, tráfico HTTP inseguro, dependencias pesadas (`material-icons-extended`), configuración faltante de Kotlin 2.0 Compose y workflows de CI.

## Licencia

Distribuido bajo licencia [MIT](LICENSE).
