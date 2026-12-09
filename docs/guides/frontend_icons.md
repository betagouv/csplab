# Icônes du front de l'ATS

On utilise les icônes de [Remix Icon](https://remixicon.com/), avec le préfixe `ri:`. Le nom de l'icône est passé en prop à `CspIcon`, ou à un composant du kit qui a une prop `icon` :

```vue
<CspIcon name="ri:user-add-line" />
<CspButton icon="ri:add-line" aria-label="Ajouter" />
```

Le registre `src/web/frontend/src/app/icons.generated.ts` importe au build toutes les icônes utilisées, ce qui évite les appels à l'API d'[Iconify](https://iconify.design/docs/).

## Dans csplab

- `pnpm icons`, depuis `src/web`, met le registre à jour après l'ajout ou le retrait d'une icône. Le registre est commité avec le composant.
- Le script cherche les noms dans les fichiers `.vue` et `.ts`. Il lui faut des noms entiers : un nom construit à la volée, comme `ri:${kind}-line`, n'est pas détecté.
- `icons.custom.ts`, dans le même dossier, contient le SVG des icônes absentes de `@iconify-icons/ri`.
- `CspIcon` a `aria-hidden="true"` : un bouton sans texte a besoin d'un `aria-label`.

## En cas de blocage

- « icons.generated.ts is out of date », au lint ou dans la CI : `pnpm icons` met le registre à jour.
- « icon(s) not found » : le nom contient une faute, ou l'icône manque dans `icons.custom.ts`. Le message liste les fichiers concernés.
- Icône vide à l'écran : la console affiche « Missing icon » et son nom. `pnpm icons` l'ajoute au registre, si ce nom est écrit en entier dans le code.
