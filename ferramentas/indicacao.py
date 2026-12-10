"""Página pública do programa Indique e Ganhe (indique-e-ganhe.html).

Estrutura da página, de cima para baixo:
  1. abertura escura com dois botões: "Quero indicar" (vai ao formulário) e "Ver as regras";
  2. formulário (logo no início, sem sumário lateral: foi um pedido do dono do projeto);
  3. regras do programa, vindas de regras_indicacao.py.

Como o formulário funciona:
  - O HTML sai `hidden`. assets/js/indicacao.js o mostra só se assets/js/supabase-config.js tiver
    url e chave; senão aparece o aviso "cadastro indisponível" (#indicacao-indisponivel).
  - O botão de enviar nasce `disabled` e só liga quando as DUAS caixas de confirmação estão marcadas.
  - O envio chama a função enviar_indicacao() do banco (supabase/schema.sql). A validação de verdade
    está no banco; a do navegador é só conforto.
  - Os nomes dos campos (name="...") são lidos por indicacao.js. Se renomear um, mude lá também.

Para mudar o TEXTO das regras, edite regras_indicacao.py, não este arquivo.
"""
from layout import _contato, botao, documento, esc, trilha_ld
from paginas import NOME, ancora, topo
import regras_indicacao as R

# Enquanto as regras forem rascunho, a página fica fora da busca e do sitemap (volta sozinha ao mudar VERSAO).
PRONTA_PARA_BUSCA = "rascunho" not in R.VERSAO

DESCRICAO = ("Indique um produtor rural para a E&E Contabilidade e ganhe o valor integral do primeiro "
             "honorário pago por ele. Veja como funciona e as regras do programa.")


def formulario():
    opcoes = "".join(f'<option value="{esc(s)}">{esc(s)}</option>' for s in R.SERVICOS)
    return f'''<div class="notice" id="indicacao-indisponivel">
  <p>O cadastro online está temporariamente indisponível. Fale com a gente pelo
  <a data-wa {_contato("whatsapp")}>WhatsApp</a> e registramos a sua indicação.</p>
  <noscript><p>Ative o JavaScript do navegador para usar o formulário.</p></noscript>
</div>
<form id="form-indicacao" class="indique-form" data-versao="{R.VERSAO}" novalidate hidden>
  <fieldset>
    <legend>Seus dados</legend>
    <div class="field"><label for="i-nome">Seu nome</label><input id="i-nome" name="nome" autocomplete="name" maxlength="120" required></div>
    <div class="field"><label for="i-fone">Seu WhatsApp</label><input id="i-fone" name="fone" type="tel" inputmode="numeric" autocomplete="tel" placeholder="(35) 99999-9999" required></div>
    <div class="field"><label for="i-pix">Sua chave Pix <span>(opcional agora)</span></label><input id="i-pix" name="pix" maxlength="120" autocomplete="off">
      <small>Pode informar depois. Antes de qualquer pagamento, confirmamos a chave com você.</small></div>
  </fieldset>
  <fieldset>
    <legend>Quem você está indicando</legend>
    <div class="field"><label for="i-ind-nome">Nome da pessoa</label><input id="i-ind-nome" name="ind_nome" maxlength="120" required></div>
    <div class="field"><label for="i-ind-fone">WhatsApp ou telefone dela</label><input id="i-ind-fone" name="ind_fone" type="tel" inputmode="numeric" placeholder="(35) 99999-9999" required></div>
    <div class="field"><label for="i-servico">Do que ela precisa? <span>(se souber)</span></label>
      <select id="i-servico" name="servico"><option value="">Não sei</option>{opcoes}</select></div>
    <div class="field"><label for="i-obs">Alguma observação? <span>(opcional)</span></label><textarea id="i-obs" name="obs" maxlength="300" rows="3"></textarea>
      <small>Não escreva dados financeiros ou sensíveis.</small></div>
  </fieldset>
  <div class="hp" aria-hidden="true"><label>Não preencha este campo<input name="site" tabindex="-1" autocomplete="off"></label></div>
  <label class="check"><input type="checkbox" name="aceite_terceiro" required><span>Declaro que a pessoa indicada sabe e concorda que eu passei o nome e o telefone dela à E&amp;E Contabilidade.</span></label>
  <label class="check"><input type="checkbox" name="aceite_regras" required><span>Li e aceito as <a href="#regras-do-programa">regras do programa</a> e a <a href="privacidade.html">Política de Privacidade</a>.</span></label>
  <button class="btn btn-solid" type="submit" disabled><span>Enviar indicação</span></button>
  <p class="form-hint" id="indicacao-dica">Marque as duas confirmações acima para poder enviar.</p>
  <p class="form-status" role="status"></p>
</form>'''


def secao(titulo, html):
    return f'<h2 id="{ancora(titulo)}" data-rise>{esc(titulo)}</h2><div data-rise>{html}</div>'


def pagina():
    blocos = (
        '<p class="notice"><span class="todo">[TODO: texto provisório — as donas e a assessoria jurídica '
        'precisam revisar as regras antes de publicar]</span></p>'
        '<h2 id="indique-agora" data-rise>Indique agora</h2>'
        '<p data-rise>Conhece um produtor rural que precisa de contabilidade? Preencha abaixo. Se ele fechar '
        'conosco e pagar o primeiro honorário, você ganha o valor integral desse honorário.</p>'
        f'<div data-rise>{formulario()}</div>'
        '<div id="regras-do-programa"></div>'
        + "".join(secao(t, h) for t, h in R.REGRAS)
    )
    acoes = (botao("Quero indicar", "#indique-agora", "btn-light")
             + '<a class="text-link" href="#regras-do-programa">Ver as regras</a>')
    corpo = topo(["Indique", "e ganhe"], "Programa de indicação",
                 ['<a href="index.html">Início</a>', "Indique e Ganhe"],
                 lead="Indique quem precisa de contabilidade e seja recompensado quando ele fechar conosco.",
                 extra="top-short", acoes=acoes)
    corpo += f'''<section class="panel light flow" id="texto">
  <div class="panel-inner">
    <div class="indique-wrap"><article class="prose">{blocos}</article></div>
  </div>
</section>'''
    scripts = '<script src="assets/js/supabase-config.js"></script>\n<script src="assets/js/indicacao.js"></script>'
    return documento(f"Indique e Ganhe | {NOME}", DESCRICAO, corpo, "indique-e-ganhe.html", classe="inner",
                     scripts=scripts, indexar=PRONTA_PARA_BUSCA,
                     ld=[trilha_ld([("Início", "index.html"), ("Indique e Ganhe", "indique-e-ganhe.html")])])
