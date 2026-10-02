#!/usr/bin/env python3
"""Curadoria das camadas vetoriais do geoportal do GDF para o Pincelism.

Baixa camadas do ArcGIS REST público do GDF
(`www.geoservicos.ide.df.gov.br/arcgis/rest/services/Publico`) num bbox e as
funde num único FeatureCollection GeoJSON, anotando em cada feição a camada de
origem em `_gdf_layer`. O ArcGIS não embute essa informação na resposta, e é
ela que o `GeoJsonProvider` (`src/providers/geojson_provider.rs`) usa para
traduzir cada feição para o dialeto OSM (edificação → `building`, massa
arbórea → `natural=wood`, pavimento → projeções de andares etc.).

Paginação pela CONTAGEM total (`returnCountOnly`), ordenada por `objectid`:
o servidor corta respostas pesadas antes de `resultRecordCount` sem sinalizar
de forma confiável (a mesma armadilha das curvas de nível,
`providers/curvas_nivel_provider.rs`). Uma camada que não chega à contagem é
erro, não um arquivo silenciosamente incompleto.

Uso:
  scripts/fetch_gdf_layers.py --bbox=-47.99,-15.86,-47.95,-15.80 --out guara.geojson
  scripts/fetch_gdf_layers.py --bbox=... --layers pavimento --append guara.geojson --out guara_v2.geojson
"""
import argparse
import json
import time
import urllib.parse
import urllib.request

BASE = "https://www.geoservicos.ide.df.gov.br/arcgis/rest/services/Publico"

# rótulo (`_gdf_layer`) → caminho da camada no serviço
LAYERS = {
    "edificacao": "CADASTRO_TERRITORIAL/FeatureServer/5",
    "lotes": "CADASTRO_TERRITORIAL/FeatureServer/10",
    "cercas_muros": "CADASTRO_TERRITORIAL/FeatureServer/0",
    # Projeções de andares acima do térreo (restituição 2016/2023): `pv_pav` é
    # a camada empilhada (1 = a primeira acima do térreo), `pv_proj` quantos
    # pavimentos ela tem, `pv_ciu` o lote/edificação. É o contorno REAL das
    # torres onde a edificação é só a envoltória do lote (`ed_geom_apr = 1`).
    "pavimento": "CADASTRO_TERRITORIAL/MapServer/4",
    # Coberturas sem paredes (abrigo, garagem coberta) e marquises de fachada.
    "telheiro": "CADASTRO_TERRITORIAL/MapServer/7",
    "marquises": "CADASTRO_TERRITORIAL/MapServer/3",
    "piscinas": "CADASTRO_TERRITORIAL/MapServer/6",
    # Campos e quadras; `cq_tipo` sem domínio publicado (ver o provedor).
    "campos_quadras": "CADASTRO_TERRITORIAL/MapServer/1",
    "arruamento": "SISTEMA_VIARIO/MapServer/8",
    "calcadas": "SISTEMA_VIARIO/MapServer/11",
    "estacionamentos": "SISTEMA_VIARIO/MapServer/13",
    "jardins": "VEGETACAO/MapServer/16",
    "massa_arborea": "VEGETACAO/MapServer/14",
}

DOMAIN_CM_MAT = {
    0: "NÃO INFORMADO", 1: "DESCONHECIDO", 2: "ALVENARIA", 3: "CONCRETO",
    4: "MADEIRA", 5: "METAL", 6: "METAL E CONCRETO", 7: "NÃO APLICÁVEL", 8: "OUTROS",
}
DOMAIN_SITUACAO = {
    0: "NÃO INFORMADO", 1: "ABANDONADO", 2: "CONSTRUÍDO",
    3: "CONSTRUÍDO, MAS EM OBRAS", 4: "DESCONHECIDO", 5: "DESTRUÍDO",
    6: "EM CONSTRUÇÃO", 7: "NÃO APLICÁVEL", 8: "OCUPADO", 9: "ESPAÇO ABERTO",
}
PAGE = 1000


def query(layer_path, bbox, extra):
    q = {
        "where": "1=1",
        "geometry": bbox,
        "geometryType": "esriGeometryEnvelope",
        "inSR": "4326",
        "spatialRel": "esriSpatialRelIntersects",
        **extra,
    }
    url = f"{BASE}/{layer_path}/query?{urllib.parse.urlencode(q)}"
    with urllib.request.urlopen(url, timeout=180) as r:
        return json.loads(r.read())


def fetch_all(layer_path, bbox):
    total = query(layer_path, bbox, {"returnCountOnly": "true", "f": "json"})["count"]
    feats = []
    while len(feats) < total:
        page = query(
            layer_path,
            bbox,
            {
                "outFields": "*",
                "outSR": "4326",
                "orderByFields": "objectid",
                "resultOffset": str(len(feats)),
                "resultRecordCount": str(PAGE),
                "f": "geojson",
            },
        ).get("features", [])
        if not page:
            break
        feats.extend(page)
        time.sleep(0.2)
    if len(feats) < total:
        raise RuntimeError(f"{layer_path}: {len(feats)} de {total} feições")
    # O serviço devolve algumas feições EM DOBRO (mesmo `objectid`, mesma
    # geometria e atributos — conferido no Guará: 591 edificações, 219 lotes e
    # 1.217 cercas), e a contagem as inclui. A cópia sai.
    seen, unique = set(), []
    for f in feats:
        oid = (f.get("properties") or {}).get("objectid")
        if oid is not None and oid in seen:
            continue
        seen.add(oid)
        unique.append(f)
    return unique


def resolve_domains(props):
    if isinstance(props.get("cm_mat"), int):
        props["cm_mat"] = DOMAIN_CM_MAT.get(props["cm_mat"], props["cm_mat"])
    for k in ("ed_situacao", "pv_situacao"):
        if isinstance(props.get(k), int):
            props[k] = DOMAIN_SITUACAO.get(props[k], props[k])
    return props


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bbox", required=True, help="oeste,sul,leste,norte (graus, WGS84)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--layers", default=",".join(LAYERS), help="rótulos separados por vírgula")
    ap.add_argument("--append", help="GeoJSON existente ao qual as camadas são acrescentadas")
    a = ap.parse_args()

    merged = {"type": "FeatureCollection", "features": []}
    if a.append:
        with open(a.append) as f:
            merged = json.load(f)
    for label in a.layers.split(","):
        feats = fetch_all(LAYERS[label], a.bbox)
        for f in feats:
            f["properties"] = resolve_domains(f.get("properties") or {})
            f["properties"]["_gdf_layer"] = label
        merged["features"].extend(feats)
        print(f"{label}: {len(feats)} feições (total {len(merged['features'])})")
    with open(a.out, "w") as f:
        json.dump(merged, f)


if __name__ == "__main__":
    main()
