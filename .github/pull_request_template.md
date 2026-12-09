<!-- Para el cierre de una fase, el PR se llama `fase-N-cierre` (PLAN.md §1.2). En otros PR, borra lo que no aplique. -->

## Qué cambia

<!-- Una o dos frases. -->

## Evidencia del criterio de salida

<!-- Tabla, número o captura. -->

## Lista del protocolo de cierre (PLAN.md §1.2)

- [ ] **Casillas:** cada casilla de la fase está marcada, descartada (✂️, con el motivo en la §19) o diferida (⏸, solo Nv2 o Nv3 que no cambian X ni el modelo).
- [ ] **Bitácora:** entrada nueva al final de `bitacora/readme.md`, con la plantilla de la §1.3. Las entradas anteriores no se reescriben.
- [ ] **Hipótesis:** `bitacora/hipotesis.md` está actualizado, con resultados (incluidas las fallidas) y su origen (equipo o IA).
- [ ] **Uso de IA:** `bitacora/uso_ia.md` dice qué propuso la IA, qué aceptamos, qué rechazamos y dónde se equivocó.
- [ ] **Fuentes** (regla 12 de la §1.4):
    - [ ] cada cifra nueva está en el registro de `FUENTES.md` §2;
    - [ ] cada fuente nueva tiene su entrada verificada en `referencias.bib`;
    - [ ] `just pdf` corre sin advertencias de citas.
- [ ] **§19 del plan**, si algo cambió.
- [ ] **`PENDIENTES.md`**: se cierra lo terminado y se agrega lo nuevo.
- [ ] **Tablero:** estado ✅, fecha de cierre (la de la fusión), nombre de la entrada, tag y "Última actualización".
- [ ] **Pruebas:** `just test` y `just lint` en verde.

**Después de fusionar** (*squash*, con el mensaje `fase N: cierre`):

```
git tag -a fase-N -m "…"
git push origin fase-N
```
