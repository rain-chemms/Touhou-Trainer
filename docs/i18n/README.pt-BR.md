# Touhou Trainer

Um treinador de desktop para Windows destinado aos 13 jogos principais de Touhou
Project. Lê e modifica a memória do jogo em tempo real e oferece multiplicadores
opcionais de dano, velocidade de movimento e cadência de tiro durante a execução.
Não modifica os arquivos do jogo e não contém dados do jogo.

![Interface screenshot](../images/screenshots/screenshot.pt-BR.png)

## Jogos compatíveis

| ID | Título oficial em inglês |
|---|---|
| TH20 | Fossilized Wonders |
| TH18 | Unconnected Marketeers |
| TH17 | Wily Beast and Weakest Creature |
| TH16 | Hidden Star in Four Seasons |
| TH15 | Legacy of Lunatic Kingdom |
| TH14 | Double Dealing Character |
| TH13 | Ten Desires |
| TH12 | Undefined Fantastic Object |
| TH11 | Subterranean Animism |
| TH10 | Mountain of Faith |
| TH08 | Imperishable Night |
| TH07 | Perfect Cherry Blossom |
| TH06 | The Embodiment of Scarlet Devil |

## Funcionalidades

- Ler, definir e bloquear o Poder, as Vidas e as Cartas de feitiço (bombas)
  atuais e, quando o jogo disponibiliza, a Pontuação atual.
- Multiplicador de dano em tempo de execução (0.10–100.00×), multiplicador de
  velocidade de movimento do jogador (0.10–10.00×) e multiplicador de cadência
  de tiro que se aplica tanto ao disparo principal quanto às opções
  (0.10–10.00×).
- Os patches são aplicados somente ao processo em execução e são restaurados
  quando o multiplicador é desativado ou o treinador é encerrado.
- Validação automática da versão do executável do jogo selecionado.
- 18 idiomas de interface e uma lista de idiomas com rolagem.
- Reconhecimento de DPI do sistema com escala automática das fontes do Tk.

## Idiomas da interface

简体中文, 繁體中文, 日本語, English, 한국어, العربية, Français, Deutsch, Español,
Русский, Italiano, Bahasa Indonesia, Tiếng Việt, Português (Brasil), ไทย, Polski,
Nederlands, Türkçe.

Consulte o [índice de idiomas](README.md) para ver os links de todos os READMEs
localizados.

## Requisitos

- Windows 10 ou 11, de 64 bits.
- Python 3.10 ou mais recente (Python 3.12 recomendado) com `tkinter` da
  biblioteca padrão.
- O PyInstaller só é necessário para compilar o executável portátil. Se não
  estiver instalado, o script de compilação o instala em um ambiente virtual
  temporário.
- O executável correspondente a uma versão compatível do jogo já deve estar em
  execução.

## Executar a partir do código-fonte

Execute a partir da raiz do projeto:

```powershell
cd th20_trainer
python th20_trainer.py
python th20_trainer.py --lang en --game th20
```

`--game` aceita os IDs listados acima. `--lang` aceita os códigos de idioma da
interface usados pelos arquivos de idioma (por exemplo, `en`, `de`, `pt-BR`,
`zh-Hans`). O treinador também pode ser iniciado com `START.bat`.

## Compilar a versão portátil

Execute a partir da raiz do projeto:

```powershell
python th20_trainer\build_release.py
```

O script valida todos os arquivos de idioma, compila o executável de arquivo
único com PyInstaller, atualiza o SHA-256 em `release/使用说明.txt` e cria
`release/TouhouTrainer-portable-win64.zip`. Os arquivos JSON localizados são
incorporados ao executável. `release/使用说明.txt` deve existir; ele está incluído
nesta árvore de código-fonte, enquanto o exe e o zip gerados não são versionados
intencionalmente.

## Estrutura do projeto

```text
Touhou Trainer/
├─ th20_trainer/
│  ├─ th20_trainer.py       # GUI, backends de memória e patches em tempo de execução
│  ├─ i18n.py               # carregamento de idiomas, aliases e fallback
│  ├─ build_release.py      # compilação da versão portátil
│  ├─ README.md             # manual técnico completo (em chinês)
│  ├─ START.bat
│  ├─ assets/
│  └─ locales/              # 18 catálogos JSON
├─ release/使用说明.txt      # manual do usuário final e arquivo de marcador/atualização de hash
├─ docs/
│  ├─ AI_HANDOFF.md         # notas detalhadas de continuação para agentes de IA
│  ├─ images/
│  └─ i18n/                 # arquivos README localizados
├─ AGENTS.md                # regras breves de entrada para agentes de IA
├─ README.md                # entrada principal do projeto
└─ .gitignore
```

## Documentação

- [Manual técnico completo (em chinês)](../../th20_trainer/README.md)
- [Notas de continuação para agentes de IA](../AI_HANDOFF.md)
- [Índice de idiomas](README.md)
- [Entrada principal do projeto](../../README.md)

## Notas e limitações

- Use o treinador apenas com jogos que você possui legalmente. Os executáveis,
  arquivos de dados e recursos do jogo não estão incluídos neste repositório.
- O treinador altera apenas a memória do processo. Fechar o treinador ou
  reiniciar o jogo restaura os valores e bytes de código originais.
- Algumas entradas compartilham um mutex de instância única (TH12, TH13 e TH14);
  execute apenas uma delas por vez.
- Se a escala de exibição do Windows for alterada com o treinador já em execução,
  a janela pode parecer temporariamente embaçada até que o treinador seja
  reiniciado. Alterações de escala em configurações com vários monitores não são
  tratadas pelo Per-Monitor V2 nesta versão.
- O texto em árabe está totalmente traduzido e é exibido na tela, mas o layout
  geral da interface continua da esquerda para a direita.
