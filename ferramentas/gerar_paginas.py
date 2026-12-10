#!/usr/bin/env python3
"""Gera as páginas estáticas do site E&E Contabilidade.

Uso (a partir da raiz do projeto):  python3 ferramentas/gerar_paginas.py

Este arquivo guarda os textos. O visual fica em:
  layout.py  — cabeçalho, rodapé, ícones e peças comuns
  home.py    — página inicial
  paginas.py — conteúdos, artigos e páginas legais
  indicacao.py + regras_indicacao.py — página pública do Indique e Ganhe e suas regras
"""
from pathlib import Path

import home
import indicacao
import paginas
from layout import DOMINIO, url

RAIZ = Path(__file__).resolve().parent.parent
NOME = "E&E Contabilidade"

# ---------------------------------------------------------------- artigos
# "resumo" responde a pergunta do título só com o que o próprio texto já diz. "fontes": só link oficial conferido.
EC132 = ('Emenda Constitucional 132/2023', 'https://www.planalto.gov.br/ccivil_03/constituicao/emendas/emc/emc132.htm')
LC214 = ('Lei Complementar 214/2025', 'https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp214.htm')
LEI8023 = ("Lei 8.023/1990 (Imposto de Renda sobre a atividade rural)", "https://www.planalto.gov.br/ccivil_03/leis/l8023.htm")
ARTIGOS = [
    {
        "slug": "reforma-tributaria-produtor-rural",
        "resumo": "a Reforma substitui gradualmente PIS, Cofins, ICMS e ISS por dois tributos, a CBS e o IBS, com transição até 2033. Para o produtor, pode mudar a forma de emitir notas, organizar documentos e negociar; o efeito depende da atividade, do porte e da forma de tributação.",
        "fontes": [EC132, LC214],
        "titulo": "Reforma Tributária: o que muda para o produtor rural?",
        "seo": "Reforma Tributária e produtor rural: o que muda",
        "desc": "Entenda de forma clara como a Reforma Tributária pode afetar o produtor rural, o que muda com CBS e IBS e como se preparar com antecedência.",
        "cat": "Reforma Tributária",
        "img": "reforma-bg.jpg",
        "lead": "A Reforma Tributária sobre o consumo muda a forma como impostos são cobrados em toda a cadeia — e o agronegócio faz parte dela.",
        "corpo": [
            ("p", "A Reforma Tributária do consumo (Emenda Constitucional 132/2023, regulamentada pela Lei Complementar 214/2025) cria um novo modelo de tributação. Em vez de vários tributos com regras diferentes, entram em cena a CBS (federal) e o IBS (estadual e municipal), que substituem gradualmente PIS, Cofins, ICMS e ISS. A transição é escalonada, com etapas até 2033."),
            ("h2", "Por que isso importa para quem produz"),
            ("p", "O produtor rural vende para cooperativas, indústrias, atacadistas e consumidores, e compra insumos, máquinas e serviços. Como o novo sistema funciona com créditos ao longo da cadeia, a forma de emitir notas, de organizar documentos e até de negociar com compradores e fornecedores pode ser afetada."),
            ("h2", "Tratamento específico para o produtor rural"),
            ("p", "A legislação prevê regras próprias para o setor agropecuário, como tratamento diferenciado para produtores de menor porte (com base em um limite de receita anual) e alíquotas reduzidas para determinados insumos e produtos. Como os detalhes dependem do tipo de atividade, do porte e da forma de tributação de cada produtor, o ideal é avaliar cada caso."),
            ("h2", "Como se preparar desde já"),
            ("ul", ["Organizar notas fiscais, contratos e comprovantes de despesas da propriedade;", "Conhecer o enquadramento fiscal atual (pessoa física ou jurídica) e como ele se comporta no novo modelo;", "Simular impactos nas vendas e nas compras mais relevantes;", "Acompanhar as regulamentações, que ainda estão sendo detalhadas."]),
            ("p", "A E&E acompanha a Reforma Tributária de perto e pode ajudar você a entender o que muda na sua propriedade."),
        ],
        "rel": ["cbs-ibs-agronegocio", "planejamento-tributario-agronegocio"],
    },
    {
        "slug": "cbs-ibs-agronegocio",
        "resumo": "a CBS é federal e o IBS é de estados e municípios. O tributo pago nas etapas anteriores gera crédito para quem compra, por isso a documentação fiscal correta pode pesar na negociação. Há regras específicas para a produção rural.",
        "fontes": [EC132, LC214],
        "titulo": "CBS e IBS: como podem impactar o agronegócio?",
        "seo": "CBS e IBS no agronegócio: impactos para o produtor",
        "desc": "O que são CBS e IBS, como funciona a não cumulatividade e quais impactos podem ser esperados para o produtor rural e o agronegócio.",
        "cat": "Reforma Tributária",
        "img": "svc-gestao.jpg",
        "lead": "CBS e IBS são os novos tributos sobre o consumo. Entenda a lógica por trás deles antes de olhar para os números.",
        "corpo": [
            ("h2", "O que são CBS e IBS"),
            ("p", "A CBS (Contribuição sobre Bens e Serviços) é federal e substitui PIS e Cofins. O IBS (Imposto sobre Bens e Serviços) é compartilhado entre estados e municípios e substitui ICMS e ISS. Juntos, formam um modelo de imposto sobre valor agregado (IVA) com regras mais uniformes."),
            ("h2", "A lógica dos créditos"),
            ("p", "No novo modelo, o tributo pago nas etapas anteriores da cadeia gera crédito para quem compra. Na prática, isso muda a forma como compradores enxergam seus fornecedores: quem consegue emitir documentos fiscais corretos e gerar crédito tende a ter mais facilidade de negociação."),
            ("h2", "Onde o agro pode sentir os efeitos"),
            ("ul", ["Compra de insumos, sementes, defensivos e máquinas;", "Venda da produção para cooperativas, indústrias e atacadistas;", "Contratação de serviços, como transporte e assistência técnica;", "Documentação fiscal e rotina de emissão de notas."]),
            ("h2", "Regras específicas do setor"),
            ("p", "A regulamentação traz tratamento específico para a produção rural, incluindo regras para produtores de menor porte e alíquotas diferenciadas para certos produtos e insumos. Os detalhes variam conforme a atividade e o enquadramento, por isso vale uma análise individual."),
            ("p", "Quer entender o que CBS e IBS significam para a sua propriedade? Fale com a equipe da E&E."),
        ],
        "rel": ["reforma-tributaria-produtor-rural", "planejamento-tributario-agronegocio"],
    },
    {
        "slug": "nota-fiscal-produtor-rural",
        "resumo": "a nota fiscal comprova a venda ou a movimentação da mercadoria e serve de base para a escrituração e o Imposto de Renda. Quando e como emitir depende do estado, da operação e do enquadramento do produtor.",
        "titulo": "Nota Fiscal Rural: o que o produtor precisa saber?",
        "seo": "Nota fiscal do produtor rural: o que você precisa saber",
        "desc": "Guia introdutório sobre nota fiscal do produtor rural: quando emitir, cuidados com o cadastro, certificado digital e boas práticas de organização.",
        "cat": "Nota Fiscal Rural",
        "img": "svc-nota-fiscal.jpg",
        "lead": "Emitir a nota fiscal corretamente protege a operação, facilita a venda e evita dores de cabeça com o fisco.",
        "corpo": [
            ("h2", "Por que a nota fiscal é tão importante"),
            ("p", "A nota fiscal comprova a venda ou a movimentação da mercadoria, sustenta a escrituração da atividade rural e é a base para a apuração de tributos e para a declaração do Imposto de Renda. Com a Reforma Tributária, a qualidade da documentação fiscal tende a ganhar ainda mais relevância."),
            ("h2", "Quando o produtor costuma emitir"),
            ("ul", ["Na venda da produção;", "Em transferências e remessas de mercadorias;", "Em determinadas operações de entrada e devolução;", "Em outras situações previstas na legislação do seu estado."]),
            ("p", "As regras variam conforme o estado, o tipo de operação e o enquadramento do produtor. Em Minas Gerais, a emissão é eletrônica, e o procedimento correto depende da situação de cada produtor."),
            ("h2", "Cuidados que evitam problemas"),
            ("ul", ["Manter o cadastro (inclusive a inscrição estadual) regular e atualizado;", "Conferir dados do comprador, produto, quantidade e valores antes de emitir;", "Guardar os arquivos das notas emitidas e recebidas pelo prazo legal;", "Manter o certificado digital dentro da validade, quando exigido."]),
            ("h2", "Tecnologia para simplificar"),
            ("p", "Ferramentas digitais ajudam a emitir notas com menos erros e a manter tudo organizado. A E&E orienta o produtor e oferece um aplicativo para facilitar essa rotina."),
        ],
        "rel": ["imposto-de-renda-produtor-rural", "reforma-tributaria-produtor-rural"],
    },
    {
        "slug": "imposto-de-renda-produtor-rural",
        "resumo": "o produtor rural pessoa física apura a atividade rural em um demonstrativo próprio da declaração anual, pela escrituração (como o Livro Caixa) ou por uma forma simplificada sobre a receita bruta.",
        "fontes": [LEI8023],
        "titulo": "Imposto de Renda do Produtor Rural",
        "seo": "Imposto de Renda do produtor rural: pontos de atenção",
        "desc": "Pontos de atenção sobre o Imposto de Renda do produtor rural pessoa física: apuração da atividade rural, escrituração e organização de documentos.",
        "cat": "Imposto de Renda",
        "img": "svc-ir.jpg",
        "lead": "A atividade rural tem regras próprias no Imposto de Renda. Conhecê-las ajuda a declarar com segurança e a planejar melhor.",
        "corpo": [
            ("h2", "A atividade rural na declaração"),
            ("p", "O produtor rural pessoa física que obtém receitas da atividade rural apura o resultado dessa atividade em um demonstrativo próprio dentro da declaração anual de Imposto de Renda. Há critérios de obrigatoriedade definidos pela Receita Federal a cada ano."),
            ("h2", "Formas de apurar o resultado"),
            ("p", "De modo geral, o resultado pode ser apurado com base na escrituração (como o Livro Caixa), que considera receitas e despesas efetivamente comprovadas, ou por uma forma simplificada prevista na legislação, com percentual sobre a receita bruta. Cada opção tem vantagens e limitações, e a melhor escolha depende do perfil da propriedade."),
            ("h2", "Organização faz diferença"),
            ("ul", ["Separar as finanças da propriedade das finanças pessoais;", "Guardar notas fiscais, recibos e comprovantes de despesas;", "Registrar financiamentos, investimentos e bens da atividade;", "Acompanhar prejuízos de anos anteriores, que podem ser compensados nos termos da lei."]),
            ("h2", "Atenção às particularidades"),
            ("p", "Sazonalidade de receitas, venda de bens da propriedade e financiamentos rurais são exemplos de situações que exigem cuidado. Um acompanhamento contábil ao longo do ano evita a correria na hora de declarar."),
        ],
        "rel": ["planejamento-tributario-agronegocio", "nota-fiscal-produtor-rural"],
    },
    {
        "slug": "holding-rural-quando-faz-sentido",
        "resumo": "pode fazer sentido quando há patrimônio rural relevante e a família quer organizar a gestão e a sucessão. Tem custos e implicações tributárias, e em alguns casos não compensa.",
        "titulo": "Holding Rural: quando faz sentido?",
        "seo": "Holding rural: quando faz sentido para a propriedade",
        "desc": "O que é uma holding rural, para que serve no planejamento patrimonial e sucessório e quais cuidados considerar antes de constituir uma.",
        "cat": "Holding Rural",
        "img": "svc-holding.jpg",
        "lead": "A holding rural pode ajudar a organizar o patrimônio e a sucessão da família produtora — mas não é solução para todos os casos.",
        "corpo": [
            ("h2", "O que é uma holding rural"),
            ("p", "É uma empresa criada para deter e administrar bens, como terras e outros ativos ligados à atividade rural. Ela pode centralizar a gestão do patrimônio e facilitar a organização da sucessão familiar."),
            ("h2", "Quando pode fazer sentido"),
            ("ul", ["Patrimônio rural relevante e que precisa de uma gestão mais organizada;", "Desejo de planejar a sucessão em vida, com regras claras entre herdeiros;", "Necessidade de separar o patrimônio da operação da atividade;", "Famílias que querem dar continuidade à propriedade ao longo das gerações."]),
            ("h2", "Cuidados antes de decidir"),
            ("p", "Constituir e manter uma holding tem custos, obrigações contábeis e implicações tributárias, como as que envolvem a transferência de bens e a doação de quotas. Em alguns casos, a estrutura não compensa. Por isso, a decisão exige análise do patrimônio, da família e dos objetivos, com apoio contábil e jurídico."),
            ("h2", "Planejamento com calma"),
            ("p", "Quanto mais cedo o assunto entra na conversa, mais opções existem. A E&E pode ajudar você a avaliar se a holding rural faz sentido para a sua realidade."),
        ],
        "rel": ["planejamento-tributario-agronegocio", "imposto-de-renda-produtor-rural"],
    },
    {
        "slug": "planejamento-tributario-agronegocio",
        "resumo": "é estudar com antecedência as alternativas legais de tributação, a partir de notas, receitas e despesas organizadas. Não tem relação com sonegação.",
        "titulo": "Planejamento tributário no agronegócio",
        "seo": "Planejamento tributário no agronegócio: por onde começar",
        "desc": "Como o planejamento tributário ajuda produtores rurais e empresas do agronegócio a organizar a operação e a tomar decisões com mais segurança.",
        "cat": "Gestão Tributária",
        "img": "svc-gestao.jpg",
        "lead": "Planejar é escolher, dentro da lei, o caminho mais adequado para a sua operação — antes que a decisão vire urgência.",
        "corpo": [
            ("h2", "O que é planejamento tributário"),
            ("p", "É o estudo antecipado das alternativas legais de tributação para reduzir riscos e organizar o fluxo de caixa. Não tem relação com sonegação: o objetivo é entender as regras e tomar decisões conscientes."),
            ("h2", "Pontos que costumam entrar na análise"),
            ("ul", ["Atuar como pessoa física ou por meio de uma empresa;", "Regime de tributação mais adequado à realidade da propriedade;", "Sazonalidade das receitas e dos custos ao longo do ano;", "Estrutura de compras, vendas e contratos com fornecedores e compradores;", "Impactos da Reforma Tributária no médio prazo."]),
            ("h2", "A base é a informação organizada"),
            ("p", "Sem dados confiáveis, não há planejamento. Notas fiscais em dia, escrituração organizada e controle de receitas e despesas permitem simular cenários e enxergar oportunidades e riscos."),
            ("h2", "Acompanhamento ao longo do ano"),
            ("p", "O planejamento tributário funciona melhor quando é contínuo: revisar o cenário periodicamente evita surpresas e prepara a propriedade para mudanças na legislação."),
        ],
        "rel": ["reforma-tributaria-produtor-rural", "holding-rural-quando-faz-sentido"],
    },
]
POR_SLUG = {a["slug"]: a for a in ARTIGOS}


ICONE_ARTIGO = {"reforma-tributaria-produtor-rural": "compass", "cbs-ibs-agronegocio": "percent",
                "nota-fiscal-produtor-rural": "filecheck", "imposto-de-renda-produtor-rural": "user",
                "holding-rural-quando-faz-sentido": "home", "planejamento-tributario-agronegocio": "chart"}


ASSUNTOS = ["Assessoria ao Produtor Rural", "Nota Fiscal Rural", "Reforma Tributária", "Imposto de Renda", "Holding Rural",
            "Certificado Digital", "Aplicativo", "Outro"]


# Cada assunto prepara a conversa sem pedir documentos ou dados fiscais.
TOPICOS_ATENDIMENTO = [
    ("nota", "Emitir nota fiscal", "file", "orientação para emitir uma nota fiscal rural",
     "Pense no produto e no tipo de venda. Se já usa um emissor, tenha o nome dele à mão."),
    ("documentos", "Organizar documentos", "folder", "ajuda para organizar os documentos da minha atividade rural",
     "Identifique o período que precisa organizar e quais notas de compra, venda e comprovantes já tem."),
    ("tributos", "Entender tributos", "percent", "orientação sobre os tributos e o planejamento da minha propriedade",
     "Anote qual operação ou decisão motivou a dúvida. Informe se existe um prazo próximo."),
    ("app", "Usar o aplicativo", "phone-app", "informações sobre como usar o aplicativo da E&E",
     "Conte se precisa de ajuda com o primeiro acesso ou com uma emissão pelo aplicativo."),
    ("certificado", "Certificado digital", "lock", "orientação sobre certificado digital",
     "Informe se é a primeira emissão, uma renovação ou uma dificuldade para usar o certificado."),
    ("geral", "Outro assunto", "mail", "orientação sobre minha atividade rural",
     "Anote o que você precisa resolver e se existe algum prazo para isso."),
]


LEGAL_PRIV = [
    ("Quem somos", "<p>Este site é mantido pela E&amp;E Contabilidade, em Bom Repouso - MG. <span class=\"todo\">[TODO: razão social, CNPJ e endereço]</span></p>"),
    ("Quais dados coletamos", "<p>Ao preencher o formulário de contato, coletamos nome, telefone/WhatsApp, e-mail, assunto e a mensagem enviada. Não coletamos dados sensíveis por meio do site.</p>"),
    ("Para que usamos", "<p>Usamos esses dados apenas para responder ao seu contato e prestar informações sobre nossos serviços. A base legal é o seu consentimento (LGPD, art. 7º, I), que pode ser retirado a qualquer momento.</p>"),
    ("Compartilhamento e armazenamento", "<p>Não vendemos dados. Eles podem ser tratados por prestadores que apoiam o envio e o armazenamento das mensagens, sob obrigações de confidencialidade. Mantemos os dados pelo tempo necessário para o atendimento e para cumprir obrigações legais.</p><p>Ferramentas que apoiam o site: Cloudflare (hospedagem e rede) e, para o programa Indique e Ganhe, Supabase (banco de dados, com servidores em São Paulo). <span class=\"todo\">[TODO: confirmar a lista final de ferramentas e a região do banco antes de publicar]</span></p>"),
    ("Programa Indique e Ganhe", "<p>Se você usa o formulário do programa de indicação, coletamos: <strong>de quem indica</strong>, nome, telefone/WhatsApp e, se informada, a chave Pix; <strong>da pessoa indicada</strong>, nome, telefone, serviço de interesse e a observação que for escrita. Esses dados são recebidos de quem indicou, que declara ter a autorização da pessoa indicada.</p><p>Usamos os dados para entrar em contato com a pessoa indicada, identificar quem indicou e pagar a recompensa. A pessoa indicada pode pedir a qualquer momento que o contato pare e que os dados dela sejam apagados. A chave Pix é confirmada com você antes de qualquer pagamento.</p><p>Guardamos os dados enquanto o programa durar para você e, no caso de indicações que não resultarem em contratação, por <span class=\"todo\">[TODO: definir prazo, sugestão de 12 meses]</span>, com apagamento depois disso. Base legal: <span class=\"todo\">[TODO: revisão jurídica da base legal para o indicador e para o indicado]</span>. O acesso a esses dados é restrito à equipe da E&amp;E, com login.</p>"),
    ("Seus direitos", "<p>Você pode solicitar confirmação de tratamento, acesso, correção, anonimização, portabilidade, eliminação dos dados e revogação do consentimento, conforme o art. 18 da LGPD. <span class=\"todo\">[TODO: canal do encarregado / e-mail de contato]</span></p>"),
    ("Cookies e estatísticas", "<p>Este site não utiliza cookies de rastreamento próprios. <span class=\"todo\">[TODO: atualizar caso sejam adicionadas ferramentas de análise ou publicidade]</span></p>"),
    ("Atualizações", "<p>Esta política pode ser atualizada. A versão vigente estará sempre nesta página.</p>"),
]
LEGAL_TERMOS = [
    ("Uso do site", "<p>Ao navegar neste site, você concorda com estes termos. O site apresenta os serviços da E&amp;E Contabilidade e conteúdos informativos sobre temas contábeis e tributários.</p>"),
    ("Caráter informativo", "<p>Os conteúdos têm finalidade informativa e não substituem a análise do caso concreto por um profissional habilitado. A legislação tributária muda com frequência.</p>"),
    ("Programa Indique e Ganhe", "<p>A participação no programa de indicação segue as regras publicadas na página <a href=\"indique-e-ganhe.html\">Indique e Ganhe</a>, na versão vigente na data da indicação.</p>"),
    ("Propriedade intelectual", "<p>Textos, marca, logotipo e demais elementos do site pertencem à E&amp;E Contabilidade ou são usados com autorização, sendo vedada a reprodução sem permissão.</p>"),
    ("Links e disponibilidade", "<p>O site pode conter links para serviços de terceiros, pelos quais não nos responsabilizamos. Podemos alterar ou suspender o site a qualquer momento.</p>"),
    ("Foro", "<p><span class=\"todo\">[TODO: definir foro e demais cláusulas com assessoria jurídica]</span></p>"),
]

# Arquivos de rastreamento e da hospedagem, gerados junto com as páginas.
def sitemap(arquivos):
    itens = "".join(f"  <url><loc>{url(a)}</loc></url>\n" for a in arquivos)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{itens}</urlset>\n')


# Um único grupo "*": vale para Googlebot e OAI-SearchBot; nenhuma regra de treinamento (GPTBot) foi mudada.
# O painel não é bloqueado aqui de propósito: o robô precisa abrir a página para ver o noindex.
ROBOTS = f"User-agent: *\nAllow: /\n\nSitemap: {DOMINIO}/sitemap.xml\n"

# Cabeçalhos lidos pela Cloudflare: tira da busca o endereço provisório *.workers.dev e o painel.
# Arquivos internos (docs, ferramentas, supabase) nem são publicados: veja .assetsignore.
HEADERS = "".join(f"{caminho}\n  X-Robots-Tag: noindex\n\n" for caminho in (
    "https://:projeto.:conta.workers.dev/*", "/programa-indicacao/*"))


def escrever(caminho, conteudo):
    destino = RAIZ / caminho
    destino.parent.mkdir(exist_ok=True)
    destino.write_text(conteudo, encoding="utf-8")


if __name__ == "__main__":
    escrever("index.html", home.render(POR_SLUG, TOPICOS_ATENDIMENTO, ASSUNTOS))
    escrever("conteudos/index.html", paginas.hub(ARTIGOS))
    for a in ARTIGOS:
        escrever(f'conteudos/{a["slug"]}.html', paginas.artigo(a, POR_SLUG))
    escrever("privacidade.html", paginas.legal("privacidade.html", "Política de Privacidade", "Como a E&E Contabilidade trata os dados pessoais coletados neste site, conforme a LGPD.", LEGAL_PRIV))
    escrever("termos.html", paginas.legal("termos.html", "Termos de Uso", "Termos de uso do site da E&E Contabilidade.", LEGAL_TERMOS))
    escrever("indique-e-ganhe.html", indicacao.pagina())
    escrever("404.html", paginas.nao_encontrada())
    publicas = ["index.html", "conteudos/index.html"] + [f'conteudos/{a["slug"]}.html' for a in ARTIGOS]
    if indicacao.PRONTA_PARA_BUSCA:
        publicas.append("indique-e-ganhe.html")
    escrever("sitemap.xml", sitemap(publicas))
    escrever("robots.txt", ROBOTS)
    escrever("_headers", HEADERS)
    print("Páginas geradas em", RAIZ)
