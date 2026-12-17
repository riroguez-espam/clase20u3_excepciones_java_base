---
name: blindar-excepciones-java
description: Guía para implementar manejo seguro de excepciones en Java usando try-catch-finally, excepciones específicas y try-with-resources sin silenciar errores.
---

# Blindar Excepciones en Java

Aplica siempre estas reglas al escribir o refactorizar manejo de errores en archivos `.java`:

1. **Captura excepciones específicas:**
   - Usa clases concretas como `NumberFormatException`, `ArithmeticException`, `IllegalArgumentException` o `IllegalStateException`.
   - **Prohibido** capturar `Throwable` o `Error` en código de aplicación.
2. **No silencies errores (`catch` vacío):**
   - Todo bloque `catch (...)` debe registrar, propagar o transformar el error de forma explícita.
   - Nunca dejes un `catch (...) {}` vacío.
3. **Usa `try-catch-finally` cuando haya limpieza obligatoria sin `AutoCloseable`:**
   - Coloca en `finally` el registro o liberación que deba ejecutarse tanto en éxito como en fallo.
4. **Usa `try-with-resources` para recursos `AutoCloseable`:**
   - Declara el recurso dentro de `try (Recurso r = ...)` para garantizar su cierre automático incluso si ocurre una excepción.
