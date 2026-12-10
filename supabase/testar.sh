#!/usr/bin/env bash
# Testa a SEGURANÇA e as validações do banco do Indique e Ganhe, falando com o Supabase real
# como se fosse um visitante do site (usa só a chave pública de assets/js/supabase-config.js).
#
# Uso (da raiz do projeto):
#   bash supabase/testar.sh            # só testes que NÃO gravam nada (seguro, pode rodar sempre)
#   bash supabase/testar.sh --gravar   # também faz 3 envios válidos (gravam linhas "TESTE APAGAR")
#
# Depois de --gravar, apague as linhas de teste: Supabase > Table Editor > indicacoes e pessoas.
# Resultado esperado de cada linha está no texto. Sai com código 1 se algo falhar.
set -u
cd "$(dirname "$0")/.."
URL=$(grep -o 'url: "[^"]*"' assets/js/supabase-config.js | cut -d'"' -f2)
KEY=$(grep -o 'chave: "[^"]*"' assets/js/supabase-config.js | cut -d'"' -f2)
[ -n "$URL" ] && [ -n "$KEY" ] || { echo "supabase-config.js sem url/chave"; exit 2; }
FALHAS=0

# confere NOME CODIGO_ESPERADO  -- e executa o curl que vier depois
confere() {
  local nome="$1" esperado="$2"; shift 2
  local saida; saida=$(curl -s -m 20 -w '\n%{http_code}' "$@")
  local codigo=${saida##*$'\n'} corpo=${saida%$'\n'*}
  if [ "$codigo" = "$esperado" ]; then echo "  ok   $nome ($codigo)"; else
    echo "  FALHA $nome: esperado $esperado, veio $codigo: ${corpo:0:140}"; FALHAS=$((FALHAS+1)); fi
}
confere_msg() {   # confere NOME MENSAGEM_DE_ERRO_ESPERADA JSON
  local nome="$1" msg="$2" json="$3"
  local saida; saida=$(curl -s -m 20 -X POST "$URL/rest/v1/rpc/enviar_indicacao" -H "apikey: $KEY" -H "Authorization: Bearer $KEY" -H "Content-Type: application/json" -d "$json")
  if echo "$saida" | grep -q "\"message\":\"$msg\""; then echo "  ok   $nome ($msg)"; else
    echo "  FALHA $nome: esperava '$msg', veio: ${saida:0:140}"; FALHAS=$((FALHAS+1)); fi
}
H=(-H "apikey: $KEY" -H "Authorization: Bearer $KEY" -H "Content-Type: application/json")
ok='"p_nome":"TESTE APAGAR","p_fone":"35900000001","p_ind_nome":"TESTE APAGAR IND","p_ind_fone":"35900000002","p_servico":"","p_pix":"","p_obs":"","p_aceite_regras":true,"p_aceite_terceiro":true,"p_versao":"teste"'

echo "Visitante NÃO pode ler nem alterar as tabelas (esperado 401):"
confere "ler pessoas"          401 "$URL/rest/v1/pessoas?select=*" "${H[@]}"
confere "ler indicacoes"       401 "$URL/rest/v1/indicacoes?select=*" "${H[@]}"
confere "inserir em pessoas"   401 -X POST "$URL/rest/v1/pessoas" "${H[@]}" -d '{"nome":"x","fone":"35900000000"}'
confere "alterar pessoas"      401 -X PATCH "$URL/rest/v1/pessoas?id=gt.0" "${H[@]}" -d '{"pix":"x"}'
confere "apagar indicacoes"    401 -X DELETE "$URL/rest/v1/indicacoes?id=gt.0" "${H[@]}"
confere "limpar_dados_antigos" 401 -X POST "$URL/rest/v1/rpc/limpar_dados_antigos" "${H[@]}" -d '{"p_meses":1}'

echo "A função enviar_indicacao recusa dados ruins (esperado 400 com o código certo):"
confere_msg "sem aceite do terceiro" aceite_obrigatorio "{${ok/\"p_aceite_terceiro\":true/\"p_aceite_terceiro\":false}}"
confere_msg "telefone inválido"      telefone_invalido  "{${ok/\"p_fone\":\"35900000001\"/\"p_fone\":\"123\"}}"
confere_msg "indicar a si mesmo"     auto_indicacao     "{${ok/\"p_ind_fone\":\"35900000002\"/\"p_ind_fone\":\"5535900000001\"}}"
confere_msg "nome curto"             nome_invalido      "{${ok/\"p_nome\":\"TESTE APAGAR\"/\"p_nome\":\"A\"}}"
confere_msg "serviço fora da lista"  servico_invalido   "{${ok/\"p_servico\":\"\"/\"p_servico\":\"Hackear\"}}"

echo "Isca de robô (campo p_site preenchido): responde 204 e NÃO grava:"
confere "isca" 204 -X POST "$URL/rest/v1/rpc/enviar_indicacao" "${H[@]}" -d "{${ok},\"p_site\":\"http://spam\"}"

if [ "${1:-}" = "--gravar" ]; then
  echo "Envios válidos (GRAVAM linhas de teste; apague depois no Table Editor):"
  confere "envio válido" 204 -X POST "$URL/rest/v1/rpc/enviar_indicacao" "${H[@]}" -d "{${ok}}"
fi
[ "$FALHAS" -eq 0 ] && echo "TUDO OK" || echo "$FALHAS falha(s)"
exit $([ "$FALHAS" -eq 0 ] && echo 0 || echo 1)
