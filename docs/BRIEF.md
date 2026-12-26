# Objetos paramétricos para um jogo de construção de cidades

Você vai criar os objetos de um jogo de construção de cidades feito em Godot 4.7.2 (Forward+, Direct3D 12, com núcleo em C++). O jogo será vendido. Nele, o jogador projeta prédios por dentro e por fora, monta o lote e a rua, e chega perto para ver os detalhes.

Você não tem acesso ao projeto. Tudo o que precisa saber dele está aqui e no pacote `kit-objetos.zip`, se ele veio anexado. Fale comigo em português do Brasil, com frases curtas.

**Fora deste trabalho:** pessoas e veículos. Eles já têm criador próprio.

## 1. O que eu quero

Todo objeto nasce de uma **receita**, não de um modelo pronto. Eu arrasto uma alça e mudo largura, altura e comprimento, e mudo também as outras características. O objeto **se refaz na hora, do jeito certo**.

Hoje o jogo só estica: a perna da mesa engrossa, a prateleira deforma, a janela ganha caixilho gordo. Isso acabou. Exemplos do que espero:

- **Mesa** mais larga ganha pés no meio, e a perna continua com a mesma grossura.
- **Sofá** mais largo ganha lugares e almofadas. **Estante** mais alta ganha prateleiras.
- **Janela** mais larga ganha folhas. O caixilho não engorda.
- **Escada** recalcula a quantidade de degraus para cada um ficar numa altura confortável.
- **Cerca** segue o traçado que eu desenho, distribui os montantes e resolve cantos e pontas.
- **Bancada de cozinha** se completa com módulos, gavetas, cuba e cooktop no lugar que eu escolher.
- **Telhado** muda de inclinação e o beiral, a cumeeira, a calha e as telhas acompanham.

Quero também:

- **Qualidade visual alta**, igual ou melhor que `reference/photos/wanted.jpg`. A foto `today.jpg` mostra o jogo hoje.
- **Desempenho máximo**: uma cidade inteira usa esses objetos ao mesmo tempo.
- **Tudo funcional**: porta e janela abrem, gaveta abre, luz acende, torneira tem lugar certo, cadeira tem ponto de sentar.
- **Ver na hora**: uma página no navegador onde eu escolho o objeto, arrasto as alças, digito medidas, troco material e cor, e monto um cômodo, uma fachada, um lote e uma rua com vários deles, sem compilar nada.

## 2. Regras

1. Sem Unreal e sem nada pago.
2. **Objeto é receita em arquivo de texto.** Nada de código próprio por objeto e nada de malha pronta importada. Se faltar uma forma, crie a forma no interpretador, para todos usarem.
3. Texturas e fontes só com licença que permita vender o jogo fechado: CC0, MIT, BSD, Apache 2.0, OFL ou CC BY. Anote origem, licença e autor.
4. Não copie produto, marca, logotipo ou desenho protegido. Marcas, livros, rótulos e telas são inventados.
5. Medidas de verdade. Use as normas brasileiras quando houver (escada, guarda-corpo, acessibilidade, sinalização) e medidas comuns de mercado no resto. Diga em `source` de onde veio.
6. Nada de objeto pela metade, botão sem função, parâmetro que não faz nada ou "em breve".
7. Me mostre imagens grandes a cada etapa, sem eu pedir. Olhe cada imagem antes, com atenção, e corrija o que estiver feio.
8. Se algo não foi testado, diga que não foi. Não invente número de desempenho.
9. Código, nomes de arquivos e de parâmetros em inglês. Nomes para o jogador em português e em inglês. A página e os textos para mim em português.

## 3. O pacote

- `reference/objects.csv`: **a lista do que criar**, com mais de mil objetos em 58 grupos. Cada linha tem o nome, o grupo, a fase, como o objeto se prende e o que se arrasta nele. Quando o jogo já tem aquele objeto, tem também o nome e a medida de hoje.
- `recipe.py`: o **interpretador de referência** das receitas. É a definição exata de como uma receita vira peças. Leia inteiro antes de começar.
- `recipe.js`: o mesmo em JavaScript, já conferido contra o de referência. Use na página.
- `examples/`: uma entrega em miniatura, com mesa, sofá, estante, janela de abrir, cerca e luminária. Mostra o formato e o comportamento, não a qualidade final.
- `reference/golden.json`: contas e montagens já resolvidas. Todo interpretador que você escrever tem que dar os mesmos números.
- `check_objects.py`: confere a entrega contra o contrato.
- `reference/rules.json`: limites de triângulos, acabamentos do jogo e formas de prender.
- `reference/today_furniture.json`: os 73 móveis do jogo no formato de hoje, com o significado de cada campo ao lado.

## 4. O que separa o bom do ruim

- **Quina arredondada** em tudo que pega luz: 1 a 5 mm em móvel e caixilho, 10 a 25 mm em alvenaria e concreto.
- **Espessura real**: chapa, vidro, tampo e tecido têm espessura. Nada flutua, nada atravessa.
- **Encontro das peças**: folga entre portas de armário, rodapé recuado, sombra onde duas peças se tocam, parafuso ou suporte onde há esforço.
- **Tecido e colchão** com volume, costura e leve afundado. Nunca caixa dura.
- **Material certo**: madeira com o veio no sentido da peça, louça lisa sem junta, metal escovado, vidro com borda, pedra só onde há pedra. O defeito de hoje: louça com desenho de azulejo e tampo com junta de piso.
- **A textura nunca estica.** Ela é medida em metros e acompanha o tamanho.
- **Variação**: livros, garrafas, mercadorias, folhas e pedras mudam com a semente, sempre a mesma para o mesmo número.
- **Árvores** com tronco, galhos e copa de verdade, não bola de folhas. Altura, copa e idade mudam a estrutura toda.
- **O que denuncia o falso**: canto vivo, objeto de uma cor só, repetição igual, proporção errada, metal que parece plástico.

## 5. Contrato com o jogo

Siga à risca. É o que faz tudo encaixar sem adaptação.

**Medidas e eixos.** Metros e graus. X para a direita, Y para cima, Z para a frente. A origem é o meio da base da caixa do objeto. Em porta e janela, a origem é o meio do vão, na parte de baixo, no eixo da parede.

**A receita**, um arquivo `objects/<grupo>/<id>.json`:

| Campo | O que é |
|---|---|
| `id`, `name` (pt e en), `group`, `place` | Os da lista. `place` diz como prende |
| `params` | O que muda. Tipos: `length`, `angle`, `count`, `ratio`, `number`, `choice`, `switch` e `material`. Os de número têm `min`, `max`, `step`, `unit` e `default` |
| `handle` de um parâmetro | A alça de arrastar. `axis`: x, y, z ou r (redondo). `still`: o lado que fica parado (`middle`, `left`, `floor`, `wall`) |
| `let` | Contas intermediárias com nome, na ordem |
| `box` | Largura, altura e profundidade que o objeto ocupa. As peças têm que preencher essa caixa e não sair dela |
| `parts` | As peças. Todo número pode ser uma conta |
| `corner`, `end` | Em cerca, muro e guarda-corpo: as peças de canto e de ponta |
| `cut` | Em porta e janela: o vão que abre na parede |
| `moving` | O que abre, corre ou gira: eixo, ponto, quanto e em quantos segundos |
| `lights` | Luzes: lugar, lúmens, temperatura de cor e abertura |
| `anchors` | Pontos de uso: sentar, deitar, mão, tomada, água, apoio, com o lado para onde a pessoa olha |
| `clear` | Espaço livre para usar: na frente, atrás e nos lados |
| `below` | Quanto desce abaixo do chão (fundação, piscina) |
| `fixed` | Os eixos que na vida real não mudam (a grossura de uma TV, por exemplo) |
| `over`, `loose`, `plain` | Exceções que o conferidor aceita: passa da caixa, não a preenche, é um sólido simples. Use só quando for verdade |
| `today` | O nome no jogo de hoje e as medidas para gerar a versão de hoje |

**Contas.** Use os nomes dos parâmetros e do `let`, os sinais comuns, comparações, `? :` e as funções de `recipe.py`. Em cada peça, `count` repete, `i` é o número da repetição e `when` liga ou desliga. `rand(k)` é o acaso do próprio objeto. Em traçados, `len` é o comprimento do trecho e `turn` o ângulo do canto.

**Formas.** `box`, `cyl`, `ball` e `puff` (almofada) o jogo já desenha. As novas são `prism` (contorno com profundidade), `lathe` (torneado), `tube` (barra ou cano por um caminho, com dobras), `sheet` (superfície curva: tecido, toldo, cuba) e `card` (folha com imagem). O significado de cada medida está em `recipe.py`. Precisa de outra forma? Acrescente no interpretador, no conferidor e na documentação, e me avise.

**Níveis de distância.** Cada peça diz em `levels` de qual nível até qual aparece: 0 perto (até 12 m), 1 médio (até 40 m), 2 longe. Essas distâncias valem para objetos de até 3 m; um objeto maior mantém cada nível tantas vezes mais longe quanto é maior (30 m: 120 m e 400 m), porque ocupa mais da tela (`ObjectLibrary.level_at`). Assim, cem livros viram um bloco de longe. Os limites de triângulos estão em `rules.json`. Quina arredondada só no nível 0.

**Materiais**, em `materials.json`: `name`, `finish` (um dos 28 acabamentos do jogo), `rgb`, `tile_m`, `rough`, `metal` e `maps` (cor, relevo com Y para cima, e oclusão, aspereza e metal juntos). As texturas são uma vez só para todos os objetos, em até 1024 × 1024. A cor muda sem trocar textura.

**O que o jogador vê.** O painel do jogo é montado sozinho a partir de `params`: nome, tipo, limites e passo. Então cada parâmetro precisa de nome claro em português, ordem lógica e limites que nunca deixem o objeto quebrado. No máximo uns dez por objeto; o resto o objeto decide sozinho. Cada objeto tem uma foto de 512 × 512 com fundo transparente em `pictures/<id>.png`, três quartos, mesma luz e mesma câmera em todas.

**Já funcionando hoje.** Para os 73 móveis que o jogo já tem, gere também `export/today_furniture.json`, no formato exato do arquivo de referência, com todos os 73 na mesma ordem. A função `bake` de `recipe.py` faz isso. Nela só valem as quatro formas de hoje, sem peça girada. Por isso uma peça pode ser marcada `"today": "skip"` (fica de fora) ou `"today": "only"` (só entra lá).

**No Godot 4.7.2**, entregue um complemento que funcione só de copiar a pasta para dentro de um projeto:

- GDScript com todos os tipos declarados e zero aviso, com os avisos tratados como erro (tipos não declarados, acesso inseguro, variável sem uso). Sem biblioteca externa e sem compilar nada.
- O interpretador em GDScript, conferido contra `golden.json`, e o mesmo em C++20 sem dependência nenhuma, em `native/recipe.h` e `native/recipe.cpp`, com um teste contra `golden.json`. É ele que entra no núcleo do jogo.
- Shaders `.gdshader` para madeira, tecido, louça, metal, vidro, folha e piso, com a mesma aparência da página.
- O objeto na cena:

```gdscript
class_name ObjectView extends Node3D
func setup(library: ObjectLibrary, id: StringName, values: Dictionary[StringName, Variant], object_seed: int) -> void
func change(param: StringName, value: Variant) -> void  # refaz só o que mudou
func handles() -> Array[ObjectHandle]  # alças para arrastar: lugar, eixo, limites
func open(part: StringName, share: float) -> void  # portas, gavetas, janelas
func light(on: bool) -> void
func set_level(level: int) -> void  # 0 perto, 1 médio, 2 longe
func release() -> void
```

- `ObjectLibrary` carrega receitas e materiais e **reaproveita**: objetos com os mesmos valores usam a mesma malha, e muitos iguais são desenhados em `MultiMesh`.

**Metas de desempenho**, para uma RTX 3060 em 1920 × 1080: arrastar uma alça sem travar, com o objeto refeito em até 4 ms na página e em até 1 ms no C++; 5.000 objetos variados na cena em até 3 ms de placa de vídeo; até 500 MB de memória de vídeo. Se você não tiver placa de vídeo, não invente a medida: entregue a contagem de triângulos, desenhos e megabytes, e uma cena que mede na minha máquina.

## 6. A página

- Lista com busca, grupos e fotos. Objeto grande no centro, girando com o mouse.
- Alças nos lados, em cima e nos cantos. A medida aparece enquanto arrasto. Encaixe a cada 1, 5 ou 10 cm, com tecla para soltar o encaixe. Também posso digitar o número.
- Painel com todos os parâmetros, materiais e cores. Desfazer, refazer, copiar, voltar ao padrão e variar pela semente.
- Abrir portas e gavetas, acender luzes, ver os pontos de uso e trocar o nível de distância.
- Quatro cenas para montar de verdade: um cômodo com paredes, uma fachada com vãos, um lote e um trecho de rua. Objetos se prendem em parede, piso, teto, vão e traçado, e não entram um no outro.
- Um editor de receita ao lado: mudo uma conta e vejo o resultado na hora.

## 7. O que entregar

```
objects/
  objects/<grupo>/<id>.json   as receitas
  materials.json              materiais e licenças
  textures/                   compartilhadas
  pictures/<id>.png
  export/today_furniture.json
addons/objects/               complemento do Godot
native/recipe.h recipe.cpp    interpretador em C++, com teste
studio/                       a página
demo/                         cena do Godot com as quatro cenas e a medição
docs/HOW_TO_ADD.md            como criar um objeto novo, do zero
```

**Ordem:**

1. **A base**: as formas desenhadas, materiais, luz e a página, com **seis objetos em qualidade final**: sofá, mesa, estante, janela de abrir, escada reta e cerca. Me mostre e espere eu ver.
2. **Fase 1 da lista**, grupo por grupo: primeiro tudo que começa com `build`, que é o modo construção; depois `interior`, `city` e `nature`. Junto, os 73 móveis no formato de hoje.
3. O complemento do Godot e o C++, assim que o modo construção estiver pronto.
4. **Fase 2** e depois **fase 3**.

São muitos objetos. O segredo é a **família**: uma receita bem feita de armário resolve cozinha, banheiro, escritório e escola, mudando os valores. Faça o miolo comum uma vez e reaproveite. Mas cada item da lista precisa existir com o próprio `id`, medidas certas e aparência própria.

## 8. Como trabalhar

1. Veja primeiro o que o seu ambiente tem: internet, Python, Node, Godot, compilador C++, navegador sem janela e placa de vídeo. Me diga em poucas linhas o que falta e como vai contornar.
2. Para cada objeto: pesquise a medida real, escreva a receita, veja em seis tamanhos diferentes, corrija e só então passe ao próximo.
3. Rode o conferidor o tempo todo. Ele testa cada objeto nos limites e em 40 combinações sorteadas. Se ele acusar algo certo, corrija a receita, nunca o conferidor.
4. Salve o trabalho a cada grupo pronto, para nada se perder se a sessão acabar.
5. Se faltar tempo ou espaço, entregue menos grupos completos, nunca todos pela metade. Diga até onde chegou.

**Imagens que quero ver de cada grupo:** uma folha com todos os objetos no tamanho normal, e uma folha com três deles em seis tamanhos cada. A cada etapa, as quatro cenas montadas, de perto e de longe, de dia e à noite.

## 9. Quando está pronto

- `python check_objects.py objects --phase N` termina com "no fault", com N igual à fase entregue.
- Os três interpretadores, JavaScript, GDScript e C++, dão os números do `golden.json`. Acrescente a ele as suas formas novas.
- A pasta abre em um projeto vazio do Godot 4.7.2 sem erro nem aviso. Se não puder rodar o Godot aí, diga claramente que isso não foi testado.
- Você olhou todas as folhas e nenhuma mostra peça solta, atravessada ou esticada, vão torto, textura deformada ou objeto fora de escala ao lado de uma pessoa de 1,75 m.
- As licenças estão completas.

No fim, me diga em poucas linhas: o que está pronto, o que não foi testado e o que falta.
