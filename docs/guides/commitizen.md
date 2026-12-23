# commitizen

[commitizen](https://commitizen-tools.github.io/commitizen/) vérifie le format des messages de commit et des titres de PR. La règle est déclarée une seule fois, dans `cz.toml`, pour le commit et la PR. [CONTRIBUTING.md](../../CONTRIBUTING.md) donne un exemple.

## Dans csplab

- Au commit, le hook `commit-msg` vérifie le message.
- Sur une PR, la CI vérifie le titre. À la fusion, GitHub reprend ce titre, ou le message du commit quand la PR n'en a qu'un.
- La CI ne vérifie pas le titre des PR de [Dependabot](pnpm.md), qu'il écrit en anglais.
- À la publication, [git-cliff](https://git-cliff.org/docs/) range le changelog à partir de ces messages, selon `src/web/cliff.toml`.

`mise x -- cz commit` pose les questions une par une et compose le message. `mise x --` lance `cz` à la version installée par [mise](mise.md).

## En cas de blocage

- Message refusé au commit : le hook affiche un exemple valide. Le sujet compte 76 caractères au plus.
- Titre de PR refusé : le corriger sur GitHub relance la CI.
