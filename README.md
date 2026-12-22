# ¿Cuándo se estabiliza cada métrica en la ACB?

A partir de cuántos intentos, usos o minutos las estadísticas de un jugador dicen más señal que ruido. Catorce métricas y diez temporadas de liga regular (2016/17 a 2025/26), con las reglas fijadas **antes** de mirar los datos.

- **Reglas:** [`docs/preregistro.md`](docs/preregistro.md), commiteado antes de calcular nada
- **Método:** [`docs/metodo.md`](docs/metodo.md)
- **Datos:** [`data/README.md`](data/README.md)

## Reproducir

Requiere Python 3.12 y [uv](https://docs.astral.sh/uv/).

```bash
make setup      # uv sync
make analisis   # regenera outputs/ (semilla fija)
make test
```

## Estructura

```
data/               jugador-partido por temporada y diccionario
docs/               preregistro y método
src/estabilizacion/ métricas, fiabilidad por mitades, prueba predictiva y gráficos
scripts/            analisis.py; extraer_datos.py (procedencia de data/)
tests/              pytest
outputs/            resultados.json, umbrales.json, tablas y figuras
```

## Licencia

Código MIT (`LICENSE`). Los datos proceden de acb.com y no se licencian aquí: ver `data/README.md`.
