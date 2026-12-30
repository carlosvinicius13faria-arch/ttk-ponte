"""Renderiza dois vídeos originais aproveitando o pipeline local da série."""
from __future__ import annotations

import importlib.util
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = Path(r"C:\Users\Bruno\Desktop\videotik\Dia 1\generate_day1.py")
spec = importlib.util.spec_from_file_location("pipeline_videotik", SOURCE)
m = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(m)
m.HERE = HERE


def cfg(lines, post, pinned, sources):
    return {"lines": lines, "post": post, "pinned": pinned, "sources": sources}


VIDEOS = {
    "video_novo_01_cebola": cfg(
        [
            ("Caralho, sabia que a cebola faz teu olho chorar?", "gancho", "onion", "CARALHO, SABIA DESSA?"),
            ("Sem nem encostar nele, olha que absurdo.", "contexto", "eye", "SEM ENCOSTAR"),
            ("Você corta e arrebenta as células dela.", "contexto", "cells", "CÉLULAS ABERTAS"),
            ("Aí começa uma reação química na tábua.", "contexto", "board", "REAÇÃO QUÍMICA"),
            ("Enzimas guardadas encontram compostos dentro da cebola.", "explicação", "enzyme", "ENZIMAS EM AÇÃO"),
            ("Essa mistura fabrica uma substância que evapora fácil.", "explicação", "vapor", "VAI PRO AR"),
            ("O nome é complicado pra caralho.", "explicação", "molecule", "NOME COMPLICADO"),
            ("Mas o efeito você já conhece bem.", "explicação", "eye", "VOCÊ CONHECE"),
            ("Ela sobe pelo ar e chega nos olhos.", "explicação", "vapor", "ATÉ TEUS OLHOS"),
            ("O contato irrita a superfície do olho.", "explicação", "eye", "IRRITAÇÃO"),
            ("Teu corpo responde soltando lágrimas para lavar aquilo.", "explicação", "tears", "DEFESA DO CORPO"),
            ("Não, você não ficou emocionado com o almoço.", "virada", "board", "NÃO É EMOÇÃO"),
            ("É uma defesa automática do seu corpo.", "virada", "tears", "DEFESA AUTOMÁTICA"),
            ("E aqui entra a virada que ajuda.", "virada", "fridge", "TEM UM TRUQUE"),
            ("Cebola gelada costuma liberar menos desse irritante.", "dica", "cold", "CEBOLA GELADA"),
            ("O frio desacelera a reação química no corte.", "dica", "snow", "REAÇÃO MAIS LENTA"),
            ("Uma faca afiada também faz diferença.", "dica", "knife", "FACA AFIADA"),
            ("Ela rompe menos células que uma lâmina cega.", "dica", "cells", "MENOS CÉLULAS"),
            ("Então menos partículas irritantes podem alcançar teu olho.", "dica", "compare", "MENOS IRRITANTE"),
            ("Dá pra reduzir essa merda, sem prometer milagre.", "cuidado", "eye", "MENOS, NÃO ZERO"),
            ("Porque zerar as lágrimas é outra história.", "cuidado", "tears", "NÃO TEM MILAGRE"),
            ("A cozinha vira um laboratório em segundos.", "fecho", "lab", "LABORATÓRIO"),
            ("Qual truque funciona de verdade na tua casa?", "fecho", "question", "QUAL TRUQUE?"),
        ],
        "A cebola transforma a cozinha num laboratório 🧅 Qual truque salva teus olhos?\n#esseabsurdo #curiosidades #ciencia #cebola",
        "Geladeira, faca afiada ou aceitar o choro: qual é o teu método?",
        [
            "https://www.loc.gov/everyday-mysteries/categories/food-and-nutrition/item/why-does-chopping-an-onion-make-you-cry/",
            "https://www.acs.org/molecule-of-the-week/archive/p/syn-propanethial-s-oxide.html",
            "https://www.acs.org/content/dam/acsorg/pressroom/reactions/infographics/chemistry-life-hacks.pdf",
        ],
    ),
    "video_novo_02_jupiter": cfg(
        [
            ("Caralho, sabia que Júpiter não tem chão pra pousar?", "gancho", "jupiter", "CADÊ O CHÃO?"),
            ("De longe ele parece uma bola de nuvens.", "contexto", "jupiter", "BOLA DE NUVENS"),
            ("Mas não são nuvens fofinhas, porra.", "contexto", "cloud", "NÃO É FOFINHO"),
            ("É um gigante feito principalmente de hidrogênio e hélio.", "contexto", "atoms", "HIDROGÊNIO + HÉLIO"),
            ("Imagina mandar uma sonda direto pra dentro.", "viagem", "probe", "MANDAR UMA SONDA"),
            ("Ela atravessa camadas de nuvens gigantes.", "viagem", "cloud", "CAMADAS DE NUVENS"),
            ("E encontra tempestades que cobrem áreas enormes.", "viagem", "storm", "TEMPESTADES"),
            ("Mas cadê aquela superfície para aterrissar?", "virada", "ground", "CADÊ A PISTA?"),
            ("A resposta é: não existe chão definido.", "virada", "ground", "SEM CHÃO DEFINIDO"),
            ("Nada parecido com o solo da Terra.", "virada", "earth", "NÃO É A TERRA"),
            ("Quanto mais fundo, maior a pressão.", "descida", "gauge", "PRESSÃO SOBE"),
            ("E a temperatura também vai subindo.", "descida", "heat", "CALOR SOBE"),
            ("O hidrogênio fica cada vez mais comprimido.", "descida", "atoms", "GÁS COMPRIMIDO"),
            ("Em certas profundidades, ele se comporta como líquido.", "descida", "liquid", "VIRA FLUIDO"),
            ("Mais abaixo, pode assumir um estado metálico.", "descida", "metal", "ESTADO METÁLICO"),
            ("Sim, hidrogênio metálico. Que loucura é essa?", "virada", "metal", "HIDROGÊNIO METÁLICO"),
            ("A pressão e o calor destruiriam a sonda.", "perigo", "probe", "SONDA DESTRUÍDA"),
            ("Antes de ela explorar o interior inteiro.", "perigo", "gauge", "MUITO MAIS FUNDO"),
            ("E aquela mancha vermelha vista de longe?", "curiosidade", "jupiter", "MANCHA VERMELHA"),
            ("É uma tempestade que existe há séculos.", "curiosidade", "storm", "HÁ SÉCULOS"),
            ("Pousar lá é uma ideia de merda.", "fecho", "ground", "PÉSSIMA IDEIA"),
            ("Mas explorar esse planeta revelaria muita coisa.", "fecho", "probe", "EXPLORAR DE LONGE"),
            ("Você mandaria outra sonda ou ficaria de longe?", "fecho", "question", "MANDARIA UMA SONDA?"),
        ],
        "Júpiter parece ter chão… até você tentar pousar 🪐 Mandaria uma sonda?\n#esseabsurdo #curiosidades #ciencia #jupiter",
        "Você mandaria outra sonda para descobrir mais sobre Júpiter?",
        ["https://science.nasa.gov/jupiter/jupiter-facts/"],
    ),
    "video_novo_03_insetos": cfg(
        [
            ("Caralho! E se todos os insetos sumissem hoje?", "gancho", "bug", "SUMIRAM TODOS!"),
            ("Primeiro, você comemora de chinelo na mão.", "contexto", "mosquito", "FIM DOS MOSQUITOS"),
            ("Adeus mosquito das três da manhã, porra!", "contexto", "mosquito", "PAZ À NOITE"),
            ("Só que a conta chega, e é foda.", "virada", "bug", "A CONTA CHEGA"),
            ("Abelhas, moscas e besouros também saem de cena.", "explicação", "bee", "TODOS SUMIRAM"),
            ("Muitos levam pólen de flor em flor.", "explicação", "flower", "PÓLEN VIAJA"),
            ("Sem esse corre, várias plantas produzem menos frutos.", "explicação", "flower", "MENOS FRUTOS"),
            ("A feira perderia opções aos poucos, cacete.", "explicação", "fruit", "MENOS OPÇÕES"),
            ("Calma: teu arroz não some num estalo.", "cuidado", "fruit", "NÃO É INSTANTÂNEO"),
            ("Nem toda lavoura depende desses bichos.", "cuidado", "fruit", "NEM TODAS"),
            ("Mas várias frutas e sementes sofreriam.", "explicação", "bug", "COM O TEMPO"),
            ("E tem outro pepino nessa merda.", "virada", "bug", "TEM MAIS"),
            ("Pássaros, morcegos e peixes comem muitos insetos.", "explicação", "bird", "VIRAM COMIDA"),
            ("Imagina fechar o restaurante deles sem avisar.", "explicação", "web", "SEM COMIDA"),
            ("Essas cadeias alimentares teriam de se reorganizar.", "explicação", "soil", "CADEIA ALIMENTAR"),
            ("No chão, insetos também reciclam matéria morta.", "explicação", "soil", "RECICLAGEM"),
            ("Fungos e bactérias continuariam trabalhando, claro.", "cuidado", "leaf", "OUTROS AJUDAM"),
            ("Mas perder essa equipe bagunça o sistema.", "cuidado", "leaf", "PERDA ENORME"),
            ("Tem vantagem: muitas pragas sumiriam também.", "virada", "mosquito", "PRAGAS TAMBÉM"),
            ("Só que você comprou o pacote completo, campeão.", "fecho", "bug", "PACOTE COMPLETO"),
            ("Menos polinização, menos comida pra vários animais.", "fecho", "flower", "MENOS PÓLEN"),
            ("E ecossistemas tentando preencher um buraco enorme.", "fecho", "web", "TEIA DA VIDA"),
            ("Apertaria o botão ou deixava o mosquito viver?", "fecho", "question", "APERTARIA O BOTÃO?"),
        ],
        "E se todos os insetos sumissem? 🐝 Parece ótimo… até olhar o resto.\n#esseabsurdo #curiosidades #ciencia #insetos",
        "Você apertaria o botão que faz todos os insetos sumirem?",
        [
            "https://files.ipbes.net/ipbes-web-prod-public-files/downloads/pdf/ipbes_4_19_en.pdf",
            "https://www.fao.org/pollination/about/en/",
            "https://research.fs.usda.gov/fishwildlife/invertebrates",
            "https://www.fao.org/4/a0100e/a0100e05.htm",
        ],
    ),
    "video_novo_04_atrito": cfg(
        [
            ("Caralho! E se o atrito sumisse por um minuto?", "gancho", "slide", "SUMIU O ATRITO"),
            ("Você dá um passo e o pé desliza.", "contexto", "slide", "PÉ ESCORREGA"),
            ("Parece pista de gelo, só que pior, porra.", "contexto", "ice", "PIOR QUE GELO"),
            ("Atrito aparece quando superfícies encostadas resistem ao deslizamento.", "explicação", "surface", "ATRITO"),
            ("Ele ajuda teu tênis a agarrar o chão.", "explicação", "shoe", "PÉ NO CHÃO"),
            ("Sem isso, andar vira uma coreografia de merda.", "virada", "slide", "NÃO DÁ PRA ANDAR"),
            ("Você empurra o chão, mas escorrega para trás.", "explicação", "slide", "ESCORREGA"),
            ("Carros teriam dificuldade para arrancar e frear.", "explicação", "car", "SEM FREIO"),
            ("O pneu precisa agarrar o asfalto.", "explicação", "tire", "PNEU ESCORREGA"),
            ("Até segurar um copo vira desafio, cacete.", "virada", "cup", "COPO FOGE"),
            ("Ele escaparia fácil entre seus dedos.", "explicação", "cup", "ESCAPA"),
            ("Mas nem tudo sairia voando para sempre.", "cuidado", "air", "CALMA"),
            ("O ar ainda frearia objetos em movimento.", "cuidado", "air", "AR FREIA"),
            ("E paredes continuariam barrando seu caminho.", "cuidado", "wall", "PAREDES EXISTEM"),
            ("O problema seria controlar cada movimento.", "explicação", "slide", "SEM CONTROLE"),
            ("Bicicletas e escadas virariam péssimas ideias.", "explicação", "bike", "MÁ IDEIA"),
            ("Na cozinha, pratos escorregariam da mão.", "explicação", "plate", "PRATOS VOANDO"),
            ("Que beleza, né? Um caos do caralho.", "virada", "chaos", "CAOS"),
            ("Depois de um minuto, o atrito voltaria.", "fecho", "clock", "VOLTOU"),
            ("Só que tudo estaria fora do lugar.", "fecho", "chaos", "TUDO BAGUNÇADO"),
            ("Uma força invisível segura muita coisa.", "fecho", "surface", "FORÇA INVISÍVEL"),
            ("Inclusive tua dignidade em pé, parceiro.", "fecho", "shoe", "TUA DIGNIDADE"),
            ("Aguentaria sessenta segundos sem cair de bunda?", "fecho", "question", "AGUENTARIA?"),
        ],
        "E se o atrito sumisse por um minuto? Seu tênis pediria demissão. 👟\n#esseabsurdo #curiosidades #ciencia #atrito",
        "Você cairia primeiro ou conseguiria ficar de pé?",
        ["https://openstax.org/books/university-physics-volume-1/pages/6-2-friction", "https://openstax.org/books/physics/pages/4-2-newtons-first-law-of-motion-inertia"],
    ),
    "video_novo_05_plastico": cfg(
        [
            ("Caralho! E se todo plástico desaparecesse agora?", "gancho", "plastic", "PLÁSTICO SUMIU"),
            ("Você pensa: maravilha, menos lixo no mar.", "contexto", "sea", "MENOS LIXO"),
            ("Só que seu celular começa a desmontar, porra.", "virada", "phone", "CELULAR FALHOU"),
            ("Plástico está na carcaça e nos cabos.", "explicação", "phone", "EM TODO LUGAR"),
            ("Também isola fios e protege componentes.", "explicação", "wires", "ISOLAMENTO"),
            ("Carros perderiam peças, painéis e revestimentos.", "explicação", "car", "CARROS"),
            ("Muita embalagem de comida sumiria junto.", "explicação", "market", "EMBALAGENS"),
            ("E o supermercado viraria bagunça do caralho.", "virada", "market", "BAGUNÇA"),
            ("Mas o problema sério aparece nos hospitais.", "virada", "hospital", "HOSPITAIS"),
            ("Seringas, tubos e bolsas usam polímeros plásticos.", "explicação", "medical", "MATERIAL MÉDICO"),
            ("Alguns equipamentos precisariam de substitutos imediatamente.", "explicação", "medical", "SUBSTITUTOS"),
            ("Não é só trocar tudo por vidro, cacete.", "cuidado", "glass", "NÃO É SIMPLES"),
            ("Vidro pesa, quebra e tem outras limitações.", "cuidado", "glass", "LIMITAÇÕES"),
            ("Papel também não resolve cada uso.", "cuidado", "paper", "NEM PAPEL"),
            ("Olha que merda: dependemos bastante desse material.", "virada", "plastic", "DEPENDÊNCIA"),
            ("Isso não torna poluição plástica aceitável.", "cuidado", "sea", "POLUIÇÃO"),
            ("Descartáveis desnecessários ainda causam danos ambientais.", "explicação", "trash", "DANOS"),
            ("E reciclar sozinho não conserta tudo.", "explicação", "recycle", "NÃO BASTA"),
            ("A solução exige reduzir usos dispensáveis.", "solução", "reuse", "REDUZIR"),
            ("E criar alternativas seguras onde fazem sentido.", "solução", "reuse", "ALTERNATIVAS"),
            ("No cenário, o lixo plástico some.", "fecho", "sea", "SUMIU"),
            ("Só que funções úteis também desaparecem.", "fecho", "hospital", "CUSTO OCULTO"),
            ("Você apertaria esse botão ou pensaria melhor?", "fecho", "question", "APERTARIA?"),
        ],
        "E se todo plástico sumisse? O alívio dura até olhar o hospital. ♻️\n#esseabsurdo #curiosidades #ciencia #plastico",
        "Você apertaria o botão que faz todo plástico sumir?",
        ["https://www.epa.gov/plastics/about-plastic-products-and-plastic-pollution", "https://www.epa.gov/facts-and-figures-about-materials-waste-and-recycling/plastics-material-specific-data"],
    ),
    "video_novo_06_aneis": cfg(
        [
            ("Caralho! E se a Terra ganhasse anéis hoje?", "gancho", "rings", "TERRA COM ANÉIS"),
            ("O céu ficaria bonito pra cacete.", "contexto", "sky", "QUE CÉU"),
            ("Mas aquilo não seria uma estrada espacial.", "virada", "rings", "NÃO É ESTRADA"),
            ("Anéis são incontáveis pedaços seguindo órbitas.", "explicação", "particles", "PEDAÇOS EM ÓRBITA"),
            ("Os de Saturno incluem gelo e rochas.", "explicação", "saturn", "GELO E ROCHA"),
            ("Cada fragmento viaja em sua própria faixa.", "explicação", "particles", "CADA UM VIAJA"),
            ("Aqui, a aparência dependeria da sua latitude.", "explicação", "sky", "MUDA A VISÃO"),
            ("O mesmo anel pareceria diferente em cidades distintas.", "explicação", "cities", "OUTRA PERSPECTIVA"),
            ("De noite, pedaços poderiam refletir luz solar.", "explicação", "night", "BRILHO NOTURNO"),
            ("Imagina fazer selfie com essa porra.", "humor", "selfie", "SELFIE ESPACIAL"),
            ("Só que o espetáculo teria consequências reais.", "virada", "shadow", "TEM UM CUSTO"),
            ("Anéis densos poderiam projetar sombras na Terra.", "explicação", "shadow", "SOMBRA"),
            ("Menos luz chegaria a algumas regiões.", "explicação", "shadow", "MENOS LUZ"),
            ("A intensidade dependeria da posição e espessura.", "cuidado", "ringwidth", "DEPENDE DO ANEL"),
            ("Satélites teriam uma vizinhança bem mais complicada.", "explicação", "satellite", "SATÉLITES"),
            ("Partículas em órbita exigiriam trajetórias cuidadosas.", "explicação", "satellite", "DESVIAR"),
            ("Colisões seriam risco para missões espaciais.", "explicação", "collision", "RISCO DE COLISÃO"),
            ("Não significa apocalipse instantâneo, calma aí.", "cuidado", "earth", "CALMA"),
            ("Nem que anéis cairiam todos de uma vez.", "cuidado", "rings", "NÃO CAEM TODOS"),
            ("Para durar, precisariam de órbitas estáveis.", "explicação", "orbit", "ÓRBITAS ESTÁVEIS"),
            ("Parece decoração, mas é física pra caralho.", "fecho", "sky", "FÍSICA REAL"),
            ("E essa decoração cobraria trabalho dos engenheiros.", "fecho", "satellite", "TRABALHO EXTRA"),
            ("Você aceitaria esse céu sobre sua casa?", "fecho", "question", "ACEITARIA?"),
        ],
        "E se a Terra ganhasse anéis? Bonito pra cacete, mas tem consequências. 🪐\n#esseabsurdo #curiosidades #ciencia #aneis",
        "Você queria ver anéis no céu da sua cidade?",
        ["https://science.nasa.gov/saturn/facts/", "https://science.nasa.gov/image-detail/pia00335-3/"],
    ),
    "video_novo_07_branquias": cfg(
        [
            ("Caralho! E se você respirasse debaixo d'água?", "gancho", "ocean", "RESPIRAR NA ÁGUA"),
            ("Você pula no mar achando que virou peixe.", "contexto", "dive", "VIREI PEIXE?"),
            ("Mas teus pulmões não fazem esse serviço, porra.", "virada", "lungs", "PULMÕES NÃO"),
            ("Peixes usam brânquias para captar oxigênio dissolvido.", "explicação", "gills", "BRÂNQUIAS"),
            ("Esse oxigênio está na água, separado dela.", "explicação", "oxygen", "OXIGÊNIO DISSOLVIDO"),
            ("Respirar água exigiria um órgão completamente diferente.", "explicação", "gills", "OUTRO ÓRGÃO"),
            ("Vamos fingir que você ganhou brânquias.", "hipótese", "gills", "GANHOU BRÂNQUIAS"),
            ("Aí sim, a praia vira teu quintal.", "humor", "reef", "NOVO QUINTAL"),
            ("Só que nadar fundo traz outro problema.", "virada", "deep", "TEM MAIS"),
            ("A pressão aumenta conforme você desce.", "explicação", "pressure", "PRESSÃO AUMENTA"),
            ("Teus ouvidos sentiriam isso primeiro, cacete.", "explicação", "ears", "OUVIDOS"),
            ("Mais fundo, o corpo enfrenta pressões maiores.", "explicação", "deep", "CADA VEZ MAIOR"),
            ("Brânquias não resolveriam frio nem correntes.", "cuidado", "current", "OUTROS RISCOS"),
            ("E água salgada não vira bebida automaticamente.", "cuidado", "salt", "NÃO É BEBIDA"),
            ("Seu corpo ainda precisaria de água potável.", "explicação", "fresh", "ÁGUA POTÁVEL"),
            ("Também seria difícil conversar com os amigos.", "humor", "talk", "CONVERSAR?"),
            ("O som viaja diferente dentro da água.", "explicação", "sound", "SOM DIFERENTE"),
            ("E a luz diminui com profundidade.", "explicação", "light", "MENOS LUZ"),
            ("No escuro, ver ficaria complicado pra caralho.", "virada", "dark", "ESCURIDÃO"),
            ("Então respirar seria só a primeira etapa.", "fecho", "gills", "SÓ O COMEÇO"),
            ("Vida marinha exige várias adaptações juntas.", "fecho", "reef", "VÁRIAS ADAPTAÇÕES"),
            ("Você seria mergulhador estranho, não tubarão.", "fecho", "shark", "NÃO É TUBARÃO"),
            ("Mergulharia mesmo ou voltaria correndo pra areia?", "fecho", "question", "MERGULHARIA?"),
        ],
        "E se desse para respirar debaixo d'água? Brânquias seriam só o começo. 🐠\n#esseabsurdo #curiosidades #ciencia #oceanos",
        "Você iria até onde nesse mergulho?",
        ["https://naturalhistory.si.edu/education/teaching-resources/life-science/webinar-what-makes-fish-so-fishy", "https://oceanservice.noaa.gov/facts/pressure.html", "https://oceanexplorer.noaa.gov/ocean-fact/animal-pressure/"],
    ),
    "video_novo_08_ultravioleta": cfg(
        [
            ("Caralho! E se seus olhos vissem ultravioleta?", "gancho", "eye", "VISÃO ULTRAVIOLETA"),
            ("Você olharia flores: que porra é essa?", "contexto", "flower", "FLORES DIFERENTES"),
            ("Muitas exibem padrões invisíveis para nós.", "explicação", "flower", "PADRÕES OCULTOS"),
            ("Abelhas enxergam parte dessa luz refletida.", "explicação", "bee", "ABELHAS VEEM"),
            ("Os desenhos podem apontar caminhos até néctar.", "explicação", "nectar", "CAMINHO AO NÉCTAR"),
            ("Só que isso não seria filtro colorido gratuito.", "virada", "eye", "TEM UM CUSTO"),
            ("Ultravioleta tem comprimento de onda menor que visível.", "explicação", "light", "OUTRA LUZ"),
            ("Nosso cristalino normalmente bloqueia grande parte dela.", "explicação", "lens", "CRISTALINO BLOQUEIA"),
            ("Ele ajuda a proteger o interior dos olhos.", "explicação", "eye", "PROTEÇÃO"),
            ("Para enxergar UV, seu sistema visual mudaria.", "hipótese", "vision", "VISÃO DIFERENTE"),
            ("Precisaria deixar essa luz chegar à retina.", "hipótese", "retina", "ATÉ A RETINA"),
            ("E interpretar o sinal com receptores adequados.", "hipótese", "receptors", "INTERPRETAR"),
            ("Não bastaria desbloquear opção no cérebro, cacete.", "humor", "brain", "NÃO É CONFIGURAÇÃO"),
            ("Mais UV entrando exigiria proteção extra.", "cuidado", "glasses", "PROTEÇÃO EXTRA"),
            ("Exposição excessiva pode prejudicar os olhos.", "cuidado", "eye", "CUIDADO"),
            ("E sua pele continuaria vulnerável ao Sol.", "cuidado", "sun", "PELE VULNERÁVEL"),
            ("Ver o perigo não torna você imune.", "virada", "sun", "NÃO DÁ IMUNIDADE"),
            ("Que superpoder de merda sem óculos, hein?", "humor", "glasses", "CADÊ OS ÓCULOS?"),
            ("Por outro lado, plantas ganhariam desenhos surpreendentes.", "fecho", "flower", "DESENHOS"),
            ("Objetos comuns talvez parecessem bem diferentes.", "fecho", "objects", "OUTRO MUNDO"),
            ("Mas depende das frequências que você enxergaria.", "cuidado", "spectrum", "DEPENDE"),
            ("Ciência não promete mundo neon em cada canto.", "fecho", "city", "SEM NEON MÁGICO"),
            ("Você toparia essa visão ou prefere a atual?", "fecho", "question", "TOPARIA?"),
        ],
        "E se você enxergasse ultravioleta? As flores mudariam de cara. 🌸\n#esseabsurdo #curiosidades #ciencia #ultravioleta",
        "Você queria enxergar essa parte da luz?",
        ["https://science.nasa.gov/ems/10_ultravioletwaves/", "https://pmc.ncbi.nlm.nih.gov/articles/PMC4763141/"],
    ),
    "video_novo_09_raios": cfg(
        [
            ("Caralho! E se todos os raios sumissem?", "gancho", "storm", "SEM RAIOS"),
            ("Primeiro: menos susto na janela, porra.", "contexto", "window", "MENOS SUSTO"),
            ("Nuvens ainda poderiam trazer vento e chuva.", "cuidado", "cloud", "CHUVA CONTINUA"),
            ("A ausência de raio não cancela nuvens.", "cuidado", "cloud", "NÃO CANCELA NUVENS"),
            ("Também haveria menos incêndios iniciados por descargas.", "explicação", "fire", "MENOS INCÊNDIOS"),
            ("E menos acidentes elétricos durante tempestades.", "explicação", "storm", "MENOS ACIDENTES"),
            ("Parece um negócio bom pra cacete.", "virada", "sky", "PARECE BOM"),
            ("Só que raios participam da química atmosférica.", "explicação", "atmosphere", "QUÍMICA DO AR"),
            ("A descarga quebra moléculas de nitrogênio atmosférico.", "explicação", "nitrogen", "NITROGÊNIO"),
            ("Parte vira compostos que chegam ao solo.", "explicação", "soil", "ATÉ O SOLO"),
            ("A chuva ajuda a carregar esses compostos.", "explicação", "rain", "CHUVA CARREGA"),
            ("Plantas aproveitam algumas formas desse nitrogênio.", "explicação", "plant", "NUTRIENTES"),
            ("Mas calma: isso não alimenta tudo sozinho.", "cuidado", "plant", "NÃO É TUDO"),
            ("Bactérias também fazem grande parte desse serviço.", "explicação", "bacteria", "BACTÉRIAS"),
            ("E agricultura usa outras fontes de nitrogênio.", "explicação", "farm", "OUTRAS FONTES"),
            ("Logo, plantas não morreriam no dia seguinte.", "cuidado", "plant", "NÃO É IMEDIATO"),
            ("O efeito dependeria de lugar e tempo.", "cuidado", "map", "DEPENDE"),
            ("Além disso, raios ajudam a observar tempestades.", "explicação", "storm", "OBSERVAR"),
            ("Sem eles, o céu ficaria menos dramático.", "humor", "sky", "CÉU SEM FLASH"),
            ("E eu perderia meu susto favorito, merda.", "humor", "window", "SEM SUSTO"),
            ("O cenário parece simples até olhar ecossistemas.", "fecho", "forest", "OLHA O TODO"),
            ("Menos perigo imediato, mas mudanças químicas possíveis.", "fecho", "atmosphere", "TROCA COMPLEXA"),
            ("Você desligaria os raios ou deixaria acontecer?", "fecho", "question", "DESLIGARIA?"),
        ],
        "E se os raios sumissem? Menos susto, mas uma mudança na química do ar. ⚡\n#esseabsurdo #curiosidades #ciencia #raios",
        "Você desligaria os raios de vez?",
        ["https://gmd-prod.cmdl.noaa.gov/education/info_activities/pdfs/TBI_nitrogen_cycle.pdf", "https://www.weather.gov/phi/ThunderstormDefinition"],
    ),
}


def motif(name, video, i):
    I = m.PALETTE["ink"]
    T = m.PALETTE["teal"]
    Y = m.PALETTE["yellow"]
    C = m.PALETTE["coral"]
    W = m.PALETTE["white"]
    c, r, l, p, x = m.circ, m.rect, m.line, m.path, m.txt
    if name == "question":
        return original_motif(name, video, i)
    if name in {"onion", "board", "cold", "snow", "knife", "fridge", "compare", "lab"}:
        s = p("M360 790 Q165 790 185 600 Q195 420 360 405 Q525 420 535 600 Q555 790 360 790Z", C, I, 12)
        s += p("M360 405 Q330 355 360 305 Q390 355 360 405Z", T, I, 8)
        for a in (-80, 0, 80):
            s += p(f"M{360+a} 450 Q{300+a} 580 {360+a} 750", "none", W, 6)
        if name == "board":
            s += r(150, 795, 420, 48, Y, 13, I, 7)
        elif name in {"cold", "snow"}:
            for px, py in [(160, 470), (555, 430), (185, 720), (540, 750)]:
                s += x(px, py, "✳", 55, T)
        elif name == "knife":
            s += p("M165 340 L505 430 L480 465 L150 382Z", W, I, 9) + r(495, 430, 120, 35, I, 12)
        elif name == "fridge":
            s += r(155, 305, 410, 585, "none", 22, T, 14) + l(155, 610, 565, 610, T, 10)
        elif name == "compare":
            s += l(360, 360, 360, 865, I, 8) + x(230, 375, "✓", 70, T) + x(495, 375, "!", 70, C)
        elif name == "lab":
            s += p("M290 390 L425 390 M320 390 L320 570 L215 760 Q205 795 250 805 L465 805 Q510 795 495 760 L390 570 L390 390", "none", I, 12)
        return s
    if name in {"eye", "tears", "vapor"}:
        s = p("M145 570 Q360 325 575 570 Q360 815 145 570Z", W, I, 12)
        s += c(360, 570, 90, T, I, 9) + c(360, 570, 37, I)
        if name in {"tears", "vapor"}:
            for px, py in [(190, 720), (520, 730), (460, 860)]:
                s += p(f"M{px} {py-50} Q{px+37} {py+5} {px} {py+43} Q{px-37} {py+5} {px} {py-50}Z", T, I, 5)
        return s
    if name in {"cells", "enzyme", "molecule"}:
        s = ""
        for k in range(11):
            a = k * 2 * math.pi / 11
            px = round(360 + 200 * math.cos(a))
            py = round(575 + 200 * math.sin(a))
            s += c(px, py, 36 if name == "cells" else 22, [T, Y, C][k % 3], I, 5)
            if name == "enzyme":
                s += l(px, py, 360, 575, I, 4)
        s += c(360, 575, 115, C if name == "cells" else Y, I, 10)
        return s
    if name in {"jupiter", "cloud", "storm", "ground", "earth"}:
        s = c(360, 575, 255, "#E8AD78", I, 12)
        clip = '<defs><clipPath id="orb"><circle cx="360" cy="575" r="246"/></clipPath></defs>'
        bands = ''.join(r(95, 390 + k * 52, 530, 22 + k % 3 * 9, ["#F5D6A7", "#B66961", "#D78F74"][k % 3], 12) for k in range(8))
        s += clip + f'<g clip-path="url(#orb)">{bands}</g>'
        s += p("M455 568 Q550 515 575 575 Q545 655 455 620 Q410 605 455 568Z", C, I, 7)
        if name == "ground":
            s += l(125, 870, 595, 870, I, 15) + l(190, 800, 520, 950, C, 18)
        elif name == "earth":
            s += c(140, 815, 100, T, I, 8) + p("M75 810 Q130 755 215 820 Q165 875 75 810Z", Y, I, 5)
        return s
    if name in {"probe", "gauge", "heat"}:
        s = r(280, 465, 160, 250, W, 35, I, 11)
        s += c(360, 540, 48, T, I, 8) + l(360, 465, 360, 345, I, 8) + c(360, 340, 16, Y, I, 4)
        s += p("M280 580 L185 650 L280 670Z", Y, I, 7) + p("M440 580 L535 650 L440 670Z", Y, I, 7)
        if name == "gauge":
            s += c(360, 785, 95, W, I, 9) + l(360, 785, 420, 745, C, 11)
        elif name == "heat":
            s += r(485, 355, 55, 390, W, 25, I, 7) + c(512, 740, 55, C, I, 7)
        return s
    if name in {"atoms", "liquid", "metal"}:
        s = ""
        if name == "liquid":
            for k in range(5):
                s += p(f"M120 {450 + k * 80} Q240 {390 + k * 80} 360 {450 + k * 80} Q480 {510 + k * 80} 600 {450 + k * 80}", "none", T, 18)
        else:
            for row in range(4):
                for col in range(4):
                    px, py = 230 + col * 90, 425 + row * 100
                    s += c(px, py, 31, [Y, T, C][(row + col) % 3], I, 5)
                    if name == "metal" and col < 3:
                        s += l(px + 31, py, px + 59, py, I, 5)
        return s
    return original_motif("question", video, i)


def environment(name, video, i):
    I, T, Y = m.PALETTE["ink"], m.PALETTE["teal"], m.PALETTE["yellow"]
    if "jupiter" in video:
        return m.circ(590, 405, 60, Y) + ''.join(m.circ((k * 93 + i * 17) % 720, 320 + (k * 127) % 540, 4, m.PALETTE["white"]) for k in range(20))
    return m.path("M85 825 L635 825 L605 905 L115 905Z", T, I, 7) + m.line(145, 400, 145, 780, I, 5) + m.line(575, 400, 575, 780, I, 5)


def effects(name, video, i, section):
    I, T, Y, C = (m.PALETTE[k] for k in ("ink", "teal", "yellow", "coral"))
    s = ""
    for k in range(9):
        px, py = 125 + (k * 71 + i * 13) % 460, 350 + (k * 97 + i * 19) % 410
        s += m.circ(px, py, 6 + k % 4, [T, Y, C][k % 3], I, 2)
    if section in {"gancho", "virada"}:
        for k in range(8):
            a = k * math.tau / 8
            x, y = 360 + 240 * math.cos(a), 575 + 235 * math.sin(a)
            s += m.line(round(x), round(y), round(x + 30 * math.cos(a)), round(y + 30 * math.sin(a)), Y, 10)
    return s


original_motif = m.motif_svg
m.motif_svg = motif
m.environment_svg = environment
m.effects_svg = effects


def captions_aligned(out, config):
    """Alinha as frases às pausas da voz; reparte palavras dentro de cada frase."""
    result = m.run(
        [m.FF, "-hide_banner", "-i", out / "voz.wav", "-af", "silencedetect=n=-36dB:d=0.09", "-f", "null", "-"],
        check=False,
    )
    length = m.duration(out / "voz.wav")
    raw = [
        (float(end) - float(dur), float(end), float(dur))
        for end, dur in re.findall(r"silence_end: ([0-9.]+) \| silence_duration: ([0-9.]+)", result.stderr)
    ]
    threshold = 0.25 if "cebola" in out.name else 0.30
    gaps = [
        (start, end)
        for start, end, dur in raw
        if dur >= threshold
        and end < length - 0.15
        and not ("jupiter" in out.name and 46.0 < start < 46.3)
    ]
    if len(gaps) != 22:
        raise RuntimeError(f"Esperadas 22 pausas entre frases; achadas {len(gaps)} em {out.name}: {gaps}")
    final_start = max(start for start, _, _ in raw)
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Palavra,Arial Black,72,&H0000EFFF,&H0000EFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,8,2,5,22,22,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ass = [header]
    srt = []
    index = 0
    for j, (speech, _, _, _) in enumerate(config["lines"]):
        words = re.findall(r"[\wÀ-ÿ]+[?!.,;:]?", speech)
        weights = [max(1, len(re.findall(r"[aeiouáéíóúâêôãõ]+", word.lower()))) for word in words]
        begin = 0.0 if j == 0 else gaps[j - 1][1]
        finish = gaps[j][0] if j < 22 else final_start
        if finish <= begin:
            raise RuntimeError(f"Pausa inválida na frase {j+1}: {begin}–{finish}")
        total = sum(weights)
        elapsed = 0
        for word, weight in zip(words, weights):
            start = begin + (finish - begin) * elapsed / total
            elapsed += weight
            stop = begin + (finish - begin) * elapsed / total
            ass.append(f"Dialogue: 0,{m.stamp(start)},{m.stamp(stop)},Palavra,,0,0,0,,{word}\n")
            def srt_time(t):
                millis = round(t * 1000)
                h, millis = divmod(millis, 3600000)
                minute, millis = divmod(millis, 60000)
                sec, millis = divmod(millis, 1000)
                return f"{h:02}:{minute:02}:{sec:02},{millis:03}"
            index += 1
            srt.append(f"{index}\n{srt_time(start)} --> {srt_time(stop)}\n{word}\n\n")
    (out / "legendas.ass").write_text("".join(ass), encoding="utf-8-sig")
    (out / "palavras.srt").write_text("".join(srt), encoding="utf-8-sig")
    print(out.name, "caption words aligned", index, flush=True)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "prepare"
    names = sys.argv[2:] or list(VIDEOS)
    for name in names:
        out = HERE / name
        out.mkdir(exist_ok=True)
        config = VIDEOS[name]
        m.write_text_assets(out, config)
        if mode in ("prepare", "all"):
            m.make_svg_layers(out, config)
            m.rasterize(out)
            m.render_previews(out)
            m.voice(out, config)
            m.make_music(out)
            captions_aligned(out, config)
        if mode == "prepare_audio":
            m.voice(out, config)
            m.make_music(out)
            captions_aligned(out, config)
        if mode in ("render", "all"):
            m.render_scenes(out)
            m.final_encode(out)
            m.validate(out)
        if mode == "recaption":
            captions_aligned(out, config)
            m.final_encode(out)
            m.validate(out)


if __name__ == "__main__":
    main()
