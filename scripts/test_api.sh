#!/usr/bin/env bash
BASE="${1:-https://127.0.0.1/api}"
J='Content-Type: application/json'
pass=0; fail=0
check() {
  if [ "$2" = "$3" ]; then echo "OK    $1 ($3)"; pass=$((pass + 1))
  else echo "FAIL  $1 (esperado $2, obtenido $3)"; fail=$((fail + 1)); fi
}
code() { curl -sk -o /dev/null -w '%{http_code}' "$@"; }
json_id() { grep -o '"id"[[:space:]]*:[[:space:]]*[0-9][0-9]*' | head -n 1 | grep -o '[0-9][0-9]*$'; }
RESP=$(curl -sk -w '\n%{http_code}' -X POST "$BASE/incidents" -H "$J" \
       -d '{"title":"Prueba automática","priority":"low"}')
check "Crear incidencia" 201 "$(tail -n 1 <<< "$RESP")"
ID=$(head -n 1 <<< "$RESP" | json_id)
check "Listar incidencias"     200 "$(code "$BASE/incidents")"
check "Consultar incidencia"   200 "$(code "$BASE/incidents/$ID")"
check "Modificar estado"       200 "$(code -X PUT "$BASE/incidents/$ID" -H "$J" \
                                       -d '{"status":"resolved"}')"
check "Añadir comentario"      201 "$(code -X POST "$BASE/incidents/$ID/comments" -H "$J" \
                                       -d '{"user_id":1,"comment":"Comentario de prueba"}')"
check "Listar comentarios"     200 "$(code "$BASE/incidents/$ID/comments")"
check "Usuario inexistente"    422 "$(code -X POST "$BASE/incidents/$ID/comments" -H "$J" \
                                       -d '{"user_id":999,"comment":"x"}')"
check "Datos no válidos"       422 "$(code -X POST "$BASE/incidents" -H "$J" -d '{"priority":"x"}')"
check "Eliminar incidencia"    204 "$(code -X DELETE "$BASE/incidents/$ID")"
check "Incidencia eliminada"   404 "$(code "$BASE/incidents/$ID")"
echo "Resultado: $pass OK, $fail FAIL"
[ "$fail" -eq 0 ]
