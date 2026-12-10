"""Regras do programa Indique e Ganhe — ÚNICO lugar onde esse texto vive.

A página pública (indique-e-ganhe.html) é gerada a partir daqui. Para mudar uma regra:
edite este arquivo e rode  python3 ferramentas/gerar_paginas.py

Cada trecho marcado com TODO é uma decisão que as donas ainda precisam tomar.
Os textos são RASCUNHO e precisam de revisão jurídica antes de ir ao ar.

Ao mudar o sentido de uma regra, aumente VERSAO: o banco guarda qual versão cada pessoa aceitou.
"""

VERSAO = "2026-12-rascunho-1"


def todo(texto):
    return f'<span class="todo">[TODO: {texto}]</span>'


# (título, HTML). O título vira item do sumário e âncora da página.
REGRAS = [
    ("Como funciona",
     "<ul>"
     "<li><strong>Você indica.</strong> Preenche o formulário com os seus dados e os de quem você quer indicar.</li>"
     "<li><strong>A E&amp;E entra em contato</strong> com a pessoa indicada para apresentar os serviços, "
     "sem compromisso.</li>"
     "<li><strong>Se ela fechar conosco</strong> e pagar o primeiro honorário, você recebe o valor integral "
     "desse primeiro honorário, conforme as regras abaixo.</li>"
     "</ul>"),

    ("Quem pode participar",
     "<p>Qualquer pessoa maior de 18 anos pode indicar. A participação é gratuita.</p>"
     f"<p>{todo('definir se clientes atuais, funcionários e parentes de funcionários podem participar')}</p>"),

    ("Quem pode ser indicado",
     "<p>Pode ser indicada pessoa ou empresa que ainda não é cliente da E&amp;E e que não esteja em "
     "negociação com o escritório. Se mais de uma pessoa indicar o mesmo contato, vale a primeira "
     "indicação registrada.</p>"
     "<p>Ao indicar, você declara que a pessoa indicada <strong>sabe e concorda</strong> que você passou o "
     "contato dela à E&amp;E. Não indique ninguém sem avisar antes.</p>"),

    ("Quando e como você recebe",
     "<p>A recompensa é devida quando a pessoa indicada contrata os serviços e <strong>paga o primeiro "
     "honorário</strong>. Ela corresponde ao valor integral desse primeiro honorário pago.</p>"
     "<ul>"
     f"<li>Validade da indicação: <strong>90 dias</strong> para a pessoa indicada fechar com a E&amp;E. {todo('donas e jurídico revisarem')}</li>"
     f"<li>Prazo para receber: não há prazo fixo definido. {todo('donas e jurídico revisarem')}</li>"
     "<li>Forma de pagamento: Pix, para a chave que você informar. Antes de pagar, a E&amp;E confirma a "
     "chave diretamente com você.</li>"
     f"<li>Limite de valor: não há limite de valor por indicação. {todo('donas e jurídico revisarem')}</li>"
     "</ul>"
     f"<p>{todo('esclarecer se a recompensa vale só para o primeiro honorário mensal ou também para taxas de abertura e outros serviços')}</p>"),

    ("O que o programa não é",
     "<p>Participar não cria vínculo de trabalho, sociedade, representação ou parceria comercial com a "
     "E&amp;E. Quem indica não negocia nem fala em nome do escritório.</p>"
     "<p>A E&amp;E não garante que a pessoa indicada vá contratar e decide, a seu critério profissional, "
     "se atende cada pedido. A recompensa só existe se as condições acima forem cumpridas.</p>"
     "<p>A E&amp;E pode alterar ou encerrar o programa. Indicações já registradas antes da mudança seguem "
     f"as regras vigentes na data em que foram feitas. {todo('revisão jurídica desta cláusula')}</p>"),

    ("Seus dados e os da pessoa indicada",
     "<p>Usamos os dados informados apenas para operar o programa: entrar em contato com a pessoa "
     "indicada, identificar quem indicou e pagar a recompensa. A pessoa indicada será contatada para "
     "apresentarmos nossos serviços e pode pedir a qualquer momento que o contato pare e que os dados "
     "dela sejam apagados.</p>"
     "<p>Você também pode pedir acesso, correção ou exclusão dos seus dados. Os detalhes estão na "
     '<a href="privacidade.html">Política de Privacidade</a>.</p>'
     "<p>Não escreva no campo de observações dados financeiros, de saúde ou outras informações "
     "sensíveis. Pedimos apenas o necessário.</p>"),

    ("Indicações inválidas",
     "<p>Indicações falsas, com dados de terceiros sem autorização, indicação de si mesmo ou feitas por "
     "meios automáticos serão desconsideradas, e a E&amp;E poderá recusar novas participações.</p>"),

    ("Dúvidas",
     "<p>Fale com a gente pelos canais da página de contato. Em caso de divergência, vale o texto "
     "desta página na versão em vigor na data da indicação.</p>"),
]

# Serviços que o formulário oferece. Mantenha igual à lista do painel e do banco (schema.sql).
SERVICOS = ["Assessoria rural", "Nota fiscal", "Livro Caixa", "Imposto de Renda",
            "Gestão tributária", "Holding rural", "Certificado digital", "Outro"]
