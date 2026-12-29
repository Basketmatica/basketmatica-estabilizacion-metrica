# ¿Cuándo se estabiliza cada métrica en la ACB?

A partir de cuántos intentos, usos o minutos las estadísticas de un jugador dicen más señal que ruido. Catorce métricas y diez temporadas de liga regular (2016/17 a 2025/26), con las reglas fijadas **antes** de mirar los datos.

- **Artículo:** [¿Cuándo fiarse de un dato?](https://basketmatica.com/2026/12/30/estabilizacion-metricas-acb/)
- **Reglas:** [`docs/preregistro.md`](docs/preregistro.md), commiteado antes de calcular nada
- **Método:** [`docs/metodo.md`](docs/metodo.md)
- **Resultados:** [`outputs/umbrales.json`](outputs/umbrales.json), [`outputs/resultados.json`](outputs/resultados.json), tablas en `outputs/tablas/` y figuras en `outputs/figuras/`
- **Notebook:** [`notebooks/metodo.ipynb`](notebooks/metodo.ipynb)
- **Datos:** [`data/README.md`](data/README.md)

## Resultados

- **El 3P% necesita 206 triples** (IC90: 165 a 250) para que la mitad de las diferencias entre jugadores sean reales. En diez temporadas solo 19 veces un jugador ha tirado tanto en una liga regular.
- **AST%, USG%, rebote y tapones** llegan en menos de 4 partidos de un jugador típico; TOV% y TL%, en 11 o 12; TS% y eFG%, en unos 25.
- **Dentro del mismo puesto** casi todo pide más muestra: el ORB% pasa de 3 a 10 partidos.
- **La corrección funciona fuera de muestra:** con 10 partidos predice el resto de la temporada mejor que el dato en bruto en al menos 9 de 10 temporadas en 13 de las 14 métricas. La excepción es el 3PAr (7 de 10), que casi no necesita corrección.

![Cuántos partidos pide cada métrica](outputs/figuras/fig1_umbrales.png)

## Reproducir

Requiere Python 3.12 y [uv](https://docs.astral.sh/uv/).

```bash
make setup      # uv sync
make analisis   # regenera outputs/ (2-3 min; semilla fija)
make test
```

## Estructura

```
data/               jugador-partido por temporada y diccionario
docs/               preregistro y método
src/estabilizacion/ métricas, fiabilidad por mitades, prueba predictiva y gráficos
scripts/            analisis.py; extraer_datos.py (procedencia de data/)
tests/              pytest
notebooks/          metodo.ipynb, el cálculo paso a paso
outputs/            resultados.json, umbrales.json, tablas y figuras
```

## Licencia

Código MIT (`LICENSE`). Los datos proceden de acb.com y no se licencian aquí: ver `data/README.md`.
